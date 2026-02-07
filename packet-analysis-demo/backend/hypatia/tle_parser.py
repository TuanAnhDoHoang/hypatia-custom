"""
TLE (Two-Line Element) Parser for Hypatia Satellite Data
Parses TLE files and extracts orbital parameters
"""

from typing import List, Dict, Any
from datetime import datetime, timedelta

class TLEParser:
    """Parse TLE files and extract satellite orbital elements"""
    
    def __init__(self, tles_file: str = None):
        self.satellites = []
        if tles_file:
            self.load_tles(tles_file)
    
    def load_tles(self, filepath: str):
        """Load and parse TLE file"""
        self.satellites = []
        
        try:
            with open(filepath, 'r') as f:
                lines = f.readlines()
            
            # TLE format: 3 lines per satellite (name, line1, line2)
            i = 0
            while i < len(lines):
                if i + 2 >= len(lines):
                    break
                
                name_line = lines[i].strip()
                line1 = lines[i + 1].strip()
                line2 = lines[i + 2].strip()
                
                # Skip if not valid TLE
                if not line1.startswith('1 ') or not line2.startswith('2 '):
                    i += 1
                    continue
                
                sat = self._parse_tle_lines(name_line, line1, line2)
                if sat:
                    self.satellites.append(sat)
                
                i += 3
            
            print(f"✅ Loaded {len(self.satellites)} satellites from TLE file")
            
        except FileNotFoundError:
            print(f"❌ TLE file not found: {filepath}")
        except Exception as e:
            print(f"❌ Error loading TLE: {e}")
    
    def _parse_tle_lines(self, name: str, line1: str, line2: str) -> Dict[str, Any]:
        """Parse TLE lines and extract orbital elements"""
        try:
            # Line 1 parsing
            sat_number = int(line1[2:7].strip())
            epoch_year = int(line1[18:20])
            epoch_day = float(line1[20:32])
            
            # Convert epoch to datetime
            year = 2000 + epoch_year if epoch_year < 57 else 1900 + epoch_year
            epoch = datetime(year, 1, 1) + timedelta(days=epoch_day - 1)
            
            # Line 2 parsing
            inclination = float(line2[8:16].strip())
            raan = float(line2[17:25].strip())  # Right Ascension of Ascending Node
            eccentricity = float('0.' + line2[26:33].strip())
            arg_perigee = float(line2[34:42].strip())
            mean_anomaly = float(line2[43:51].strip())
            mean_motion = float(line2[52:63].strip())
            
            return {
                'name': name,
                'sat_id': sat_number,
                'line1': line1,
                'line2': line2,
                'epoch': epoch,
                'inclination': inclination,
                'raan': raan,
                'eccentricity': eccentricity,
                'arg_perigee': arg_perigee,
                'mean_anomaly': mean_anomaly,
                'mean_motion': mean_motion,
            }
        
        except Exception as e:
            print(f"⚠️  Error parsing TLE: {e}")
            return None
    
    def get_satellite(self, sat_id: int) -> Dict[str, Any]:
        """Get satellite by ID"""
        for sat in self.satellites:
            if sat['sat_id'] == sat_id:
                return sat
        return None
    
    def get_satellite_by_index(self, index: int) -> Dict[str, Any]:
        """Get satellite by index"""
        if 0 <= index < len(self.satellites):
            return self.satellites[index]
        return None
    
    def get_all_satellites(self) -> List[Dict[str, Any]]:
        """Get all satellites"""
        return self.satellites

if __name__ == "__main__":
    # Test with sample TLE data
    import tempfile
    import os
    
    # Create sample TLE file
    sample_tle = """Starlink-0
1 00000U 00000A   20001.00000000  .00000000  00000-0  00000-0 0    00
2 00000  53.0000   0.0000 0000001   0.0000   0.0000 15.19000000    00
Starlink-1
1 00001U 00001A   20001.00000000  .00000000  00000-0  00000-0 0    01
2 00001  53.0000  16.3636 0000001   0.0000  16.3636 15.19000000    01
"""
    
    # Write to temp file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write(sample_tle)
        temp_file = f.name
    
    try:
        # Test parser
        parser = TLEParser(temp_file)
        
        print(f"\n📊 Test Results:")
        print(f"  Total satellites: {len(parser.satellites)}")
        
        if parser.satellites:
            sat = parser.satellites[0]
            print(f"\n  First satellite:")
            print(f"    Name: {sat['name']}")
            print(f"    ID: {sat['sat_id']}")
            print(f"    Inclination: {sat['inclination']}°")
            print(f"    Mean Motion: {sat['mean_motion']} rev/day")
            print(f"    Epoch: {sat['epoch']}")
    
    finally:
        os.unlink(temp_file)
