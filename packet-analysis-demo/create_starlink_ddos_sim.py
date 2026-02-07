#!/usr/bin/env python3
"""
Fast Starlink DDoS Pcap Generator - Optimized version
Generates smaller but realistic pcap for demo
"""

from scapy.all import *
import random

# Configuration
OUTPUT_FILE = "starlink_ddos_demo.pcap"
PACKETS_NORMAL = 100  # Normal traffic packets
PACKETS_ATTACK = 1000  # Attack packets
PACKETS_ISL = 200  # ISL routing packets

# Ground Stations
GS = {
    0: ("New_York", "10.1.0.1"),
    1: ("London", "10.1.0.2"),  # Target
    2: ("Tokyo", "10.1.0.3"),
    3: ("Sydney", "10.1.0.4"),
}

def create_packet(src_ip, dst_ip, timestamp, is_attack=False):
    """Create a packet"""
    if is_attack:
        # SYN flood attack packet
        pkt = Ether()/IP(src=src_ip, dst=dst_ip)/TCP(
            sport=random.randint(1024, 65535),
            dport=80,
            flags="S"
        )/Raw(load=b"X" * 1400)
    else:
        # Normal packet
        pkt = Ether()/IP(src=src_ip, dst=dst_ip)/TCP(
            sport=random.randint(10000, 60000),
            dport=80,
            flags="PA"
        )/Raw(load=b"Normal data")
    
    pkt.time = timestamp
    return pkt

def main():
    print("🛰️  Generating Starlink DDoS Demo Pcap...")
    
    packets = []
    base_time = time.time()
    
    # Phase 1: Normal traffic (0-10s)
    print("  Phase 1: Normal traffic...")
    for i in range(PACKETS_NORMAL):
        t = base_time + (i / 10.0)
        pkt = create_packet(GS[0][1], GS[1][1], t, is_attack=False)
        packets.append(pkt)
    
    # Phase 2: DDoS Attack (10-30s)
    print("  Phase 2: DDoS attack...")
    for attacker_id in [0, 2, 3]:  # 3 attackers
        for i in range(PACKETS_ATTACK // 3):
            t = base_time + 10 + (i / 50.0)
            pkt = create_packet(GS[attacker_id][1], GS[1][1], t, is_attack=True)
            packets.append(pkt)
    
    # Phase 3: ISL traffic
    print("  Phase 3: ISL routing...")
    for i in range(PACKETS_ISL):
        t = base_time + (i / 10.0)
        sat1 = f"10.2.{random.randint(0,5)}.{random.randint(0,11)}"
        sat2 = f"10.2.{random.randint(0,5)}.{random.randint(0,11)}"
        pkt = Ether()/IP(src=sat1, dst=sat2)/UDP(sport=5000, dport=5000)/Raw(load=b"ISL")
        pkt.time = t
        packets.append(pkt)
    
    # Sort by timestamp
    packets.sort(key=lambda p: p.time)
    
    # Write pcap
    print(f"  Writing {len(packets)} packets to {OUTPUT_FILE}...")
    wrpcap(OUTPUT_FILE, packets)
    
    print(f"\n✅ Done! Created {OUTPUT_FILE}")
    print(f"   Total packets: {len(packets)}")
    print(f"   - Normal: {PACKETS_NORMAL}")
    print(f"   - Attack: {PACKETS_ATTACK}")
    print(f"   - ISL: {PACKETS_ISL}")
    print(f"\n🎯 DDoS Target: London (10.1.0.2)")
    print(f"   Attackers: New York, Tokyo, Sydney")
    print(f"   Attack window: 10-30 seconds\n")

if __name__ == "__main__":
    main()
