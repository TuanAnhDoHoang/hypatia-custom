"""
SGP-4 Satellite Propagator
Calculates satellite positions (lat, lon, alt) at any timestamp using SGP-4 algorithm
"""

from sgp4.api import Satrec, jday
from datetime import datetime
import math
from typing import Dict, Any, Optional

class SGP4Propagator:
    """Calculate satellite positions using SGP-4 orbital propagator"""
    
    EARTH_RADIUS_KM = 6378.137  # WGS84 Earth radius
    
    def __init__(self, tle_parser):
        self.tle_parser = tle_parser
        self.satrecs = {}  # Cache of SGP-4 satellite records
        self._init_satrecs()
    
    def _init_satrecs(self):
        """Initialize SGP-4 satellite records from TLE data"""
        for sat in self.tle_parser.satellites:
            try:
                # Create Satrec from TLE lines
                satrec = Satrec.twoline2rv(sat['line1'], sat['line2'])
                self.satrecs[sat['sat_id']] = satrec
            except Exception as e:
                print(f"⚠️  Error creating Satrec for sat {sat['sat_id']}: {e}")
    
    def get_position(self, sat_id: int, timestamp: float) -> Optional[Dict[str, Any]]:
        """
        Calculate satellite position at timestamp
        
        Args:
            sat_id: Satellite ID
            timestamp: Unix timestamp (seconds since epoch)
        
        Returns:
            Dictionary with lat, lon, alt, or None if error
        """
        if sat_id not in self.satrecs:
            return None
        
        satrec = self.satrecs[sat_id]
        
        # Convert timestamp to Julian date
        dt = datetime.utcfromtimestamp(timestamp)
        jd, fr = jday(dt.year, dt.month, dt.day, 
                      dt.hour, dt.minute, dt.second + dt.microsecond / 1e6)
        
        # Propagate satellite position
        error_code, position_teme, velocity_teme = satrec.sgp4(jd, fr)
        
        if error_code != 0:
            # Propagation error
            return None
        
        # Convert TEME coordinates to geodetic (lat, lon, alt)
        lat, lon, alt = self._teme_to_geodetic(position_teme, jd, fr)
        
        return {
            'lat': lat,
            'lon': lon,
            'alt': alt,
            'position_teme_km': position_teme,
            'velocity_teme_km_s': velocity_teme,
        }
    
    def get_all_positions(self, timestamp: float) -> Dict[int, Dict[str, Any]]:
        """Get positions of all satellites at timestamp"""
        positions = {}
        
        for sat_id in self.satrecs.keys():
            pos = self.get_position(sat_id, timestamp)
            if pos:
                positions[sat_id] = pos
        
        return positions
    
    def _teme_to_geodetic(self, position_teme, jd, fr):
        """
        Convert TEME (True Equator Mean Equinox) coordinates to geodetic (lat, lon, alt)
        
        Simplified conversion - for more accuracy, use full coordinate transformation
        """
        x, y, z = position_teme
        
        # Calculate longitude (simple)
        lon = math.atan2(y, x) * 180 / math.pi
        
        # Calculate latitude and altitude (simplified)
        r_mag = math.sqrt(x**2 + y**2 + z**2)
        lat = math.asin(z / r_mag) * 180 / math.pi
        alt = r_mag - self.EARTH_RADIUS_KM
        
        # Normalize longitude to [-180, 180]
        while lon > 180:
            lon -= 360
        while lon < -180:
            lon += 360
        
        return lat, lon, alt

if __name__ == "__main__":
    # Test with sample data
    from tle_parser import TLEParser
    import tempfile
    import os
    import time
    
    # Create sample TLE
    sample_tle = """Starlink-0
1 00000U 00000A   20001.00000000  .00000000  00000-0  00000-0 0    00
2 00000  53.0000   0.0000 0000001   0.0000   0.0000 15.19000000    00
"""
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write(sample_tle)
        temp_file = f.name
    
    try:
        # Test propagator
        parser = TLEParser(temp_file)
        propagator = SGP4Propagator(parser)
        
        print(f"\n🛰️  Testing SGP-4 Propagator")
        print(f"  Loaded {len(propagator.satrecs)} satellites\n")
        
        # Get position at current time
        current_time = time.time()
        pos = propagator.get_position(0, current_time)
        
        if pos:
            print(f"  Satellite 0 position:")
            print(f"    Latitude:  {pos['lat']:>8.3f}°")
            print(f"    Longitude: {pos['lon']:>8.3f}°")
            print(f"    Altitude:  {pos['alt']:>8.2f} km")
            print(f"    TEME: ({pos['position_teme_km'][0]:.1f}, "
                  f"{pos['position_teme_km'][1]:.1f}, "
                  f"{pos['position_teme_km'][2]:.1f}) km")
        else:
            print(f"  ❌ Failed to propagate satellite position")
    
    finally:
        os.unlink(temp_file)
