"""
LEO Satellite Pcap Reader
Reads and parses pcap files from satellite network simulations
"""

from scapy.all import rdpcap, IP, TCP, UDP
from typing import List, Dict, Any
from datetime import datetime
import os

class SatellitePcapReader:
    """Reads pcap files from LEO satellite network simulations"""
    
    def __init__(self, pcap_file: str):
        self.pcap_file = pcap_file
        self.packets = []
        self.stats = {
            'total_packets': 0,
            'ground_station_packets': 0,
            'satellite_packets': 0,
            'tcp_packets': 0,
            'udp_packets': 0,
        }
    
    def load_pcap(self) -> List[Any]:
        """Load pcap file and return packets"""
        if not os.path.exists(self.pcap_file):
            raise FileNotFoundError(f"Pcap file not found: {self.pcap_file}")
        
        print(f"📂 Loading pcap: {self.pcap_file}")
        self.packets = rdpcap(self.pcap_file)
        self.stats['total_packets'] = len(self.packets)
        
        print(f"✅ Loaded {len(self.packets)} packets")
        return self.packets
    
    def parse_packet(self, pkt) -> Dict[str, Any]:
        """Parse a single packet into structured data"""
        parsed = {
            'timestamp': float(pkt.time),
            'length': len(pkt),
            'src_ip': None,
            'dst_ip': None,
            'protocol': None,
            'src_port': None,
            'dst_port': None,
            'tcp_flags': None,
            'payload_size': 0,
            'is_ground_station': False,
            'is_satellite': False,
            'is_attack': False,
        }
        
        # Parse IP layer
        if IP in pkt:
            parsed['src_ip'] = pkt[IP].src
            parsed['dst_ip'] = pkt[IP].dst
            
            # Determine if ground station or satellite
            # Ground stations: 10.1.x.x
            # Satellites: 10.2.x.x
            if pkt[IP].src.startswith('10.1.') or pkt[IP].dst.startswith('10.1.'):
                parsed['is_ground_station'] = True
                self.stats['ground_station_packets'] += 1
            if pkt[IP].src.startswith('10.2.') or pkt[IP].dst.startswith('10.2.'):
                parsed['is_satellite'] = True
                self.stats['satellite_packets'] += 1
        
        # Parse TCP
        if TCP in pkt:
            parsed['protocol'] = 'TCP'
            parsed['src_port'] = pkt[TCP].sport
            parsed['dst_port'] = pkt[TCP].dport
            parsed['tcp_flags'] = pkt[TCP].flags
            
            # Detect SYN flood (attack indicator)
            if pkt[TCP].flags == 'S' and len(pkt) > 1000:
                parsed['is_attack'] = True
            
            self.stats['tcp_packets'] += 1
            
            if hasattr(pkt[TCP], 'payload'):
                parsed['payload_size'] = len(bytes(pkt[TCP].payload))
        
        # Parse UDP
        if UDP in pkt:
            parsed['protocol'] = 'UDP'
            parsed['src_port'] = pkt[UDP].sport
            parsed['dst_port'] = pkt[UDP].dport
            self.stats['udp_packets'] += 1
            
            if hasattr(pkt[UDP], 'payload'):
                parsed['payload_size'] = len(bytes(pkt[UDP].payload))
        
        return parsed
    
    def analyze_all_packets(self) -> List[Dict[str, Any]]:
        """Parse all packets and return structured data"""
        if not self.packets:
            self.load_pcap()
        
        print(f"🔍 Analyzing {len(self.packets)} packets...")
        
        parsed_packets = []
        for pkt in self.packets:
            parsed = self.parse_packet(pkt)
            parsed_packets.append(parsed)
        
        print(f"✅ Analysis complete!")
        return parsed_packets
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get pcap statistics"""
        return self.stats
    
    def get_packets_by_timerange(self, start_time: float, end_time: float) -> List[Dict[str, Any]]:
        """Get packets within a time range"""
        parsed_packets = self.analyze_all_packets()
        return [p for p in parsed_packets if start_time <= p['timestamp'] <= end_time]
    
    def get_packets_to_target(self, target_ip: str) -> List[Dict[str, Any]]:
        """Get all packets destined to a specific IP"""
        parsed_packets = self.analyze_all_packets()
        return [p for p in parsed_packets if p['dst_ip'] == target_ip]

if __name__ == "__main__":
    # Test the reader
    reader = SatellitePcapReader("../starlink_ddos_demo.pcap")
    reader.load_pcap()
    
    packets = reader.analyze_all_packets()
    stats = reader.get_statistics()
    
    print("\n📊 Pcap Statistics:")
    print(f"  Total Packets: {stats['total_packets']}")
    print(f"  Ground Station Packets: {stats['ground_station_packets']}")
    print(f"  Satellite Packets: {stats['satellite_packets']}")
    print(f"  TCP Packets: {stats['tcp_packets']}")
    print(f"  UDP Packets: {stats['udp_packets']}")
    
    # Check attack packets
    attack_packets = [p for p in packets if p['is_attack']]
    print(f"\n🔴 Attack Packets Detected: {len(attack_packets)}")
