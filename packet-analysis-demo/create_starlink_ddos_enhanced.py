"""
Enhanced Starlink DDoS Pcap Generator
Uses REAL Hypatia ground station data instead of mock IPs

Improvements over create_starlink_ddos_sim.py:
- Real ground station IPs from Hypatia (100 cities)
- Realistic packet timing
- More varied traffic patterns
- Better attack simulation

Author: NOC Dashboard Team
Date: 2026-02-06
"""

from scapy.all import *
import random
import time as pytime

# Load Hypatia ground stations
def load_ground_stations(gs_file):
    """Load ground stations from Hypatia data"""
    ground_stations = []
    
    with open(gs_file, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Format: gs_id,name,lat,lon,elevation
            parts = line.split(',')
            if len(parts) >= 4:
                gs = {
                    'id': int(parts[0]),
                    'name': parts[1],
                    'lat': float(parts[2]),
                    'lon': float(parts[3]),
                    'ip': f"10.1.0.{int(parts[0]) + 1}"  # IP based on GS ID
                }
                ground_stations.append(gs)
    
    return ground_stations

def create_enhanced_starlink_ddos_pcap(
    gs_file,
    output_file="starlink_ddos_enhanced.pcap",
    duration=20,
    attack_start=10,
    attack_end=16
):
    """
    Create enhanced pcap with real Hypatia ground station data
    
    Args:
        gs_file: Path to Hypatia ground_stations.txt
        output_file: Output pcap filename
        duration: Total simulation duration (seconds)
        attack_start: Attack start time (seconds)
        attack_end: Attack end time (seconds)
    """
    
    print(f"🛰️  Enhanced Starlink DDoS Pcap Generator")
    print(f"  Loading ground stations from: {gs_file}")
    
    # Load ground stations
    ground_stations = load_ground_stations(gs_file)
    print(f"  ✅ Loaded {len(ground_stations)} ground stations")
    
    # Select key ground stations for our scenario
    # Find by name (case-insensitive)
    def find_gs(name):
        for gs in ground_stations:
            if name.lower() in gs['name'].lower():
                return gs
        return None
    
    # Key stations
    new_york = find_gs("New York") or ground_stations[0]
    london = find_gs("London") or ground_stations[1]
    tokyo = find_gs("Tokyo") or ground_stations[2]
    sydney = find_gs("Sydney") or ground_stations[3]
    
    print(f"\n  Key Ground Stations:")
    print(f"    New York: {new_york['name']} ({new_york['ip']})")
    print(f"    London:   {london['name']} ({london['ip']}) ← TARGET")
    print(f"    Tokyo:    {tokyo['name']} ({tokyo['ip']})")
    print(f"    Sydney:   {sydney['name']} ({sydney['ip']})")
    
    packets = []
    base_time = pytime.time()
    
    print(f"\n  Generating packets...")
    print(f"    Duration: {duration}s")
    print(f"    Attack window: {attack_start}s - {attack_end}s")
    
    # === NORMAL TRAFFIC (0 - attack_start) ===
    print(f"\n  [0-{attack_start}s] Normal traffic...")
    for t in range(0, attack_start):
        timestamp = base_time + t
        
        # Normal UDP echo traffic: NY → London
        for i in range(10):  # 10 packets/second
            pkt = Ether()/IP(src=new_york['ip'], dst=london['ip'])/UDP(dport=80, sport=random.randint(1024, 65535))/Raw(load=b"Echo request")
            pkt.time = timestamp + i * 0.1
            packets.append(pkt)
        
        # Background traffic from other stations
        if t % 2 == 0:  # Every 2 seconds
            # Tokyo → London
            pkt = Ether()/IP(src=tokyo['ip'], dst=london['ip'])/UDP(dport=80)/Raw(load=b"Background")
            pkt.time = timestamp
            packets.append(pkt)
            
            # Sydney → London
            pkt = Ether()/IP(src=sydney['ip'], dst=london['ip'])/UDP(dport=80)/Raw(load=b"Background")
            pkt.time = timestamp + 0.5
            packets.append(pkt)
    
    # === DDoS ATTACK (attack_start - attack_end) ===
    print(f"  [{attack_start}-{attack_end}s] DDoS Attack...")
    attack_duration = attack_end - attack_start
    
    for t in range(attack_start, attack_end):
        timestamp = base_time + t
        
        # Attack from New York (50 pkt/s)
        for i in range(50):
            pkt = Ether()/IP(src=new_york['ip'], dst=london['ip'])/TCP(dport=80, sport=random.randint(1024, 65535), flags="S")
            pkt.time = timestamp + i * 0.02
            packets.append(pkt)
        
        # Attack from Tokyo (50 pkt/s)
        for i in range(50):
            pkt = Ether()/IP(src=tokyo['ip'], dst=london['ip'])/TCP(dport=80, sport=random.randint(1024, 65535), flags="S")
            pkt.time = timestamp + i * 0.02
            packets.append(pkt)
        
        # Attack from Sydney (50 pkt/s)
        for i in range(50):
            pkt = Ether()/IP(src=sydney['ip'], dst=london['ip'])/TCP(dport=80, sport=random.randint(1024, 65535), flags="S")
            pkt.time = timestamp + i * 0.02
            packets.append(pkt)
    
    # === RECOVERY (attack_end - duration) ===
    print(f"  [{attack_end}-{duration}s] Recovery...")
    for t in range(attack_end, duration):
        timestamp = base_time + t
        
        # Reduced normal traffic
        for i in range(5):  # 5 packets/second (reduced)
            pkt = Ether()/IP(src=new_york['ip'], dst=london['ip'])/UDP(dport=80)/Raw(load=b"Echo request")
            pkt.time = timestamp + i * 0.2
            packets.append(pkt)
    
    # Sort packets by timestamp
    packets.sort(key=lambda p: p.time)
    
    # Write pcap
    print(f"\n  Writing pcap: {output_file}")
    wrpcap(output_file, packets)
    
    print(f"\n✅ Done!")
    print(f"  Total packets: {len(packets)}")
    print(f"  File: {output_file}")
    print(f"\n  Packet breakdown:")
    print(f"    Normal traffic (0-{attack_start}s): ~{attack_start * 10} packets")
    print(f"    Attack traffic ({attack_start}-{attack_end}s): ~{attack_duration * 150} packets")
    print(f"    Recovery ({attack_end}-{duration}s): ~{(duration - attack_end) * 5} packets")

if __name__ == "__main__":
    import sys
    import os
    
    # Default Hypatia ground stations file
    default_gs_file = "/home/anhdoo/thucTap/hypatia/paper/satellite_networks_state/gen_data/starlink_550_isls_plus_grid_ground_stations_top_100_algorithm_free_one_only_over_isls/ground_stations.txt"
    
    gs_file = sys.argv[1] if len(sys.argv) > 1 else default_gs_file
    
    if not os.path.exists(gs_file):
        print(f"❌ Error: Ground stations file not found: {gs_file}")
        print(f"Usage: python3 {sys.argv[0]} [ground_stations.txt]")
        sys.exit(1)
    
    create_enhanced_starlink_ddos_pcap(
        gs_file=gs_file,
        output_file="starlink_ddos_enhanced.pcap",
        duration=20,
        attack_start=10,
        attack_end=16
    )
