"""
Pcap Replayer Service
Replays pcap file and provides network state at any timestamp
"""

from typing import Dict, List, Any
from collections import defaultdict
import time

class PcapReplayer:
    """Replay pcap file and calculate network state over time"""
    
    def __init__(self, pcap_file: str):
        import sys
        import os
        # Add parent directory to path for imports
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
        
        from pcap_reader.pcap_reader import SatellitePcapReader
        from pcap_reader.ddos_detector import SatelliteDDoSDetector
        
        self.pcap_file = pcap_file
        self.reader = SatellitePcapReader(pcap_file)
        self.detector = SatelliteDDoSDetector()
        
        # Load and analyze pcap
        print(f"📂 Loading pcap: {pcap_file}")
        self.packets = self.reader.analyze_all_packets()
        self.alerts = self.detector.analyze_traffic(self.packets)
        
        # Calculate time range
        if self.packets:
            self.start_time = self.packets[0]['timestamp']
            self.end_time = self.packets[-1]['timestamp']
            self.duration = int(self.end_time - self.start_time) + 1
        else:
            self.start_time = 0
            self.end_time = 0
            self.duration = 0
        
        print(f"✅ Loaded {len(self.packets)} packets")
        print(f"   Duration: {self.duration} seconds")
        print(f"   Alerts: {len(self.alerts)}")
    
    def get_packets_up_to(self, relative_time: int) -> List[Dict[str, Any]]:
        """Get all packets up to relative_time (seconds from start)"""
        target_time = self.start_time + relative_time
        return [p for p in self.packets if p['timestamp'] <= target_time]
    
    def get_packets_in_window(self, relative_time: int, window_size: int = 1) -> List[Dict[str, Any]]:
        """Get packets in time window [t, t+window_size]"""
        start = self.start_time + relative_time
        end = start + window_size
        return [p for p in self.packets if start <= p['timestamp'] < end]
    
    def get_network_state(self, relative_time: int) -> Dict[str, Any]:
        """Calculate network state at relative_time"""
        
        # Get packets in current 1-second window
        window_packets = self.get_packets_in_window(relative_time, 1)
        
        # Calculate node statistics
        node_stats = self._calculate_node_stats(window_packets)
        
        # Calculate link traffic
        link_traffic = self._calculate_link_traffic(window_packets)
        
        # Get active alerts at this time
        active_alerts = [
            a for a in self.alerts 
            if a['window_time'] == relative_time
        ]
        
        return {
            'timestamp': relative_time,
            'nodes': node_stats,
            'links': link_traffic,
            'alerts': active_alerts,
            'total_packets': len(window_packets),
        }
    
    def _calculate_node_stats(self, packets: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate statistics for each node"""
        stats = defaultdict(lambda: {
            'incoming': 0,
            'outgoing': 0,
            'total': 0,
            'status': 'healthy',
            'alerts': []
        })
        
        for pkt in packets:
            if pkt['src_ip']:
                stats[pkt['src_ip']]['outgoing'] += 1
                stats[pkt['src_ip']]['total'] += 1
            
            if pkt['dst_ip']:
                stats[pkt['dst_ip']]['incoming'] += 1
                stats[pkt['dst_ip']]['total'] += 1
                
                # Detect attack status
                if pkt['is_attack'] or stats[pkt['dst_ip']]['incoming'] > 50:
                    stats[pkt['dst_ip']]['status'] = 'under_attack'
                elif stats[pkt['dst_ip']]['incoming'] > 20:
                    stats[pkt['dst_ip']]['status'] = 'high_traffic'
        
        return dict(stats)
    
    def _calculate_link_traffic(self, packets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Calculate traffic on each link"""
        link_counts = defaultdict(int)
        
        for pkt in packets:
            if pkt['src_ip'] and pkt['dst_ip']:
                link_key = f"{pkt['src_ip']}->{pkt['dst_ip']}"
                link_counts[link_key] += 1
        
        links = []
        for link_key, count in link_counts.items():
            src, dst = link_key.split('->')
            links.append({
                'source': src,
                'target': dst,
                'traffic': count,
                'bandwidth': count * 1400 * 8 / 1000000,  # Mbps (assuming 1400 bytes/pkt)
            })
        
        return links
    
    def get_topology(self) -> Dict[str, Any]:
        """Get static network topology"""
        
        # Ground stations
        ground_stations = [
            {'id': 'gs-0', 'name': 'New York', 'ip': '10.1.0.1', 'lat': 40.71, 'lon': -74.01, 'type': 'ground_station'},
            {'id': 'gs-1', 'name': 'London', 'ip': '10.1.0.2', 'lat': 51.51, 'lon': -0.13, 'type': 'ground_station'},
            {'id': 'gs-2', 'name': 'Tokyo', 'ip': '10.1.0.3', 'lat': 35.68, 'lon': 139.65, 'type': 'ground_station'},
            {'id': 'gs-3', 'name': 'Sydney', 'ip': '10.1.0.4', 'lat': -33.87, 'lon': 151.21, 'type': 'ground_station'},
        ]
        
        # Satellites (simplified - 72 satellites in 6 orbits)
        satellites = []
        for orbit in range(6):
            for sat in range(12):
                satellites.append({
                    'id': f'sat-{orbit}-{sat}',
                    'ip': f'10.2.{orbit}.{sat}',
                    'orbit': orbit,
                    'position': sat,
                    'type': 'satellite'
                })
        
        return {
            'ground_stations': ground_stations,
            'satellites': satellites,
            'duration': self.duration,
        }
    
    def get_summary(self) -> Dict[str, Any]:
        """Get overall summary"""
        attack_summary = self.detector.get_attack_summary()
        
        return {
            'total_packets': len(self.packets),
            'duration': self.duration,
            'total_alerts': len(self.alerts),
            'attack_detected': attack_summary.get('attack_detected', False),
            'main_target': attack_summary.get('main_target'),
            'attackers': attack_summary.get('attacker_ips', []),
            'attack_window': {
                'start': attack_summary.get('attack_start', 0),
                'end': attack_summary.get('attack_end', 0),
            }
        }

if __name__ == "__main__":
    # Add parent directory to path
    import sys
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
    
    # Test the replayer
    replayer = PcapReplayer("../../starlink_ddos_demo.pcap")
    
    print("\n📊 Topology:")
    topology = replayer.get_topology()
    print(f"  Ground Stations: {len(topology['ground_stations'])}")
    print(f"  Satellites: {len(topology['satellites'])}")
    
    print("\n📈 Summary:")
    summary = replayer.get_summary()
    print(f"  Attack Detected: {summary['attack_detected']}")
    print(f"  Target: {summary['main_target']}")
    print(f"  Attackers: {', '.join(summary['attackers'])}")
    
    print("\n🕐 Network State at t=10s (during attack):")
    state = replayer.get_network_state(10)
    print(f"  Packets in window: {state['total_packets']}")
    print(f"  Active alerts: {len(state['alerts'])}")
    print(f"  Nodes with traffic: {len(state['nodes'])}")
    print(f"  Active links: {len(state['links'])}")
