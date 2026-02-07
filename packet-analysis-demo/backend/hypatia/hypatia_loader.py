"""
Hypatia Data Loader
Loads all Hypatia constellation data (TLEs, ISLs, ground stations, forwarding state)
"""

from typing import Dict, List, Any, Optional
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from tle_parser import TLEParser
from sgp4_propagator import SGP4Propagator

class HypatiaDataLoader:
    """Load and manage Hypatia constellation data"""
    
    def __init__(self, gen_data_dir: str):
        """
        Initialize Hypatia data loader
        
        Args:
            gen_data_dir: Path to gen_data directory (e.g., gen_data/starlink_550_...)
        """
        self.gen_data_dir = gen_data_dir
        self.tle_parser = None
        self.propagator = None
        self.ground_stations = []
        self.isls = []
        self.loaded = False
    
    def load_all(self):
        """Load all Hypatia data"""
        print(f"📂 Loading Hypatia data from: {self.gen_data_dir}")
        
        # TLE file can be directly in gen_data_dir or in a constellation subdirectory
        tles_file = os.path.join(self.gen_data_dir, "tles.txt")
        if not os.path.exists(tles_file):
            # Try constellation subdirectory
            tles_file = os.path.join(self.gen_data_dir, "constellation", "tles.txt")
        
        if not os.path.exists(tles_file):
            raise FileNotFoundError(f"TLE file not found in {self.gen_data_dir}")
        
        print(f"  Loading TLEs from: {tles_file}")
        self.tle_parser = TLEParser(tles_file)
        self.propagator = SGP4Propagator(self.tle_parser)
        
        # Load ground stations
        gs_file = os.path.join(self.gen_data_dir, "ground_stations.txt")
        if not os.path.exists(gs_file):
            gs_file = os.path.join(self.gen_data_dir, "constellation", "ground_stations.txt")
        
        if os.path.exists(gs_file):
            print(f"  Loading ground stations from: {gs_file}")
            self.ground_stations = self._load_ground_stations(gs_file)
        else:
            print(f"  ⚠️  Ground stations file not found")
        
        # Load ISLs
        isls_file = os.path.join(self.gen_data_dir, "isls.txt")
        if not os.path.exists(isls_file):
            isls_file = os.path.join(self.gen_data_dir, "constellation", "isls.txt")
        
        if os.path.exists(isls_file):
            print(f"  Loading ISLs from: {isls_file}")
            self.isls = self._load_isls(isls_file)
        else:
            print(f"  ⚠️  ISLs file not found")
        
        self.loaded = True
        print(f"✅ Hypatia data loaded successfully!")
        print(f"   Satellites: {len(self.tle_parser.satellites)}")
        print(f"   Ground Stations: {len(self.ground_stations)}")
        print(f"   ISLs: {len(self.isls)}")
    
    def _load_ground_stations(self, filepath: str) -> List[Dict[str, Any]]:
        """Load ground stations from file"""
        ground_stations = []
        
        try:
            with open(filepath, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    
                    # Format: gs_id,name,lat,lon,elevation
                    parts = line.split(',')
                    if len(parts) >= 4:
                        gs = {
                            'id': f"gs-{parts[0]}",
                            'gs_id': int(parts[0]),
                            'name': parts[1],
                            'lat': float(parts[2]),
                            'lon': float(parts[3]),
                            'elevation': float(parts[4]) if len(parts) > 4 else 0.0,
                            'type': 'ground_station'
                        }
                        ground_stations.append(gs)
        
        except Exception as e:
            print(f"⚠️  Error loading ground stations: {e}")
        
        return ground_stations
    
    def _load_isls(self, filepath: str) -> List[Dict[str, Any]]:
        """Load ISL connections from file"""
        isls = []
        
        try:
            with open(filepath, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    
                    # Format: sat_id_1 sat_id_2
                    parts = line.split()
                    if len(parts) >= 2:
                        isl = {
                            'sat1': int(parts[0]),
                            'sat2': int(parts[1]),
                        }
                        isls.append(isl)
        
        except Exception as e:
            print(f"⚠️  Error loading ISLs: {e}")
        
        return isls
    
    def get_topology_at_time(self, timestamp: float) -> Dict[str, Any]:
        """
        Get full network topology at timestamp
        
        Args:
            timestamp: Unix timestamp
        
        Returns:
            Dictionary with satellites, ground_stations, isls
        """
        if not self.loaded:
            raise RuntimeError("Hypatia data not loaded. Call load_all() first.")
        
        # Get all satellite positions at this time
        satellites = []
        positions = self.propagator.get_all_positions(timestamp)
        
        for sat in self.tle_parser.satellites:
            sat_id = sat['sat_id']
            pos = positions.get(sat_id)
            
            if pos:
                satellites.append({
                    'id': f"sat-{sat_id}",
                    'sat_id': sat_id,
                    'name': sat['name'],
                    'lat': pos['lat'],
                    'lon': pos['lon'],
                    'alt': pos['alt'],
                    'type': 'satellite'
                })
        
        return {
            'satellites': satellites,
            'ground_stations': self.ground_stations,
            'isls': self.isls,
        }
    
    def get_satellite_position(self, sat_id: int, timestamp: float) -> Optional[Dict[str, Any]]:
        """Get position of specific satellite at timestamp"""
        if not self.loaded:
            raise RuntimeError("Hypatia data not loaded. Call load_all() first.")
        
        return self.propagator.get_position(sat_id, timestamp)

if __name__ == "__main__":
    # Test loader
    import time
    
    # Try to find gen_data directory
    gen_data_base = "/home/anhdoo/thucTap/hypatia/paper/satellite_networks_state/gen_data"
    
    if not os.path.exists(gen_data_base):
        print(f"❌ gen_data directory not found: {gen_data_base}")
        print("   Run satgenpy first: python main_starlink_550.py ...")
        exit(1)
    
    # Find starlink_550 directory
    starlink_dirs = [d for d in os.listdir(gen_data_base) if 'starlink_550' in d]
    
    if not starlink_dirs:
        print(f"❌ No starlink_550 directory found in {gen_data_base}")
        exit(1)
    
    gen_data_dir = os.path.join(gen_data_base, starlink_dirs[0])
    
    print(f"\n🛰️  Testing Hypatia Data Loader")
    print(f"  Using: {gen_data_dir}\n")
    
    try:
        # Load data
        loader = HypatiaDataLoader(gen_data_dir)
        loader.load_all()
        
        # Get topology at current time
        print(f"\n📊 Getting topology at current time...")
        topology = loader.get_topology_at_time(time.time())
        
        print(f"\n  Satellites loaded: {len(topology['satellites'])}")
        print(f"  Ground stations: {len(topology['ground_stations'])}")
        print(f"  ISLs: {len(topology['isls'])}")
        
        if topology['satellites']:
            sat = topology['satellites'][0]
            print(f"\n  First satellite:")
            print(f"    ID: {sat['sat_id']}")
            print(f"    Name: {sat['name']}")
            print(f"    Position: ({sat['lat']:.2f}°, {sat['lon']:.2f}°, {sat['alt']:.1f}km)")
        
        if topology['ground_stations']:
            gs = topology['ground_stations'][0]
            print(f"\n  First ground station:")
            print(f"    ID: {gs['gs_id']}")
            print(f"    Name: {gs['name']}")
            print(f"    Position: ({gs['lat']:.2f}°, {gs['lon']:.2f}°)")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
