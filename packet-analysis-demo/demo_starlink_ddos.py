#!/usr/bin/env python3
"""
Starlink LEO Satellite Network - DDoS Attack Demo
Complete demonstration of DDoS detection in satellite networks
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from pcap_reader.pcap_reader import SatellitePcapReader
from pcap_reader.ddos_detector import SatelliteDDoSDetector

def print_banner():
    print("\n" + "🛰️ " * 25)
    print("  STARLINK LEO SATELLITE NETWORK - DDoS ATTACK MONITORING DEMO")
    print("🛰️ " * 25 + "\n")

def main():
    print_banner()
    
    pcap_file = "starlink_ddos_demo.pcap"
    
    if not os.path.exists(pcap_file):
        print(f"❌ Error: Pcap file not found: {pcap_file}")
        print("\n💡 Run this first to generate pcap:")
        print(f"   python3 create_starlink_ddos_sim.py\n")
        return 1
    
    print("📋 Demo Scenario:")
    print("  - Constellation: Starlink-550 (Simplified)")
    print("  - Ground Stations: 4 (New York, London, Tokyo, Sydney)")
    print("  - Attack Type: Distributed Denial of Service (DDoS)")
    print("  - Attack Method: SYN Flood")
    print("  - Target: London Ground Station (10.1.0.2)")
    print("  - Attackers: New York, Tokyo, Sydney")
    print("  - Attack Window: 10-30 seconds")
    print()
    
    # Step 1: Load and analyze pcap
    print("=" * 70)
    print("STEP 1: Loading Satellite Network Traffic")
    print("=" * 70)
    
    reader = SatellitePcapReader(pcap_file)
    packets = reader.analyze_all_packets()
    stats = reader.get_statistics()
    
    print(f"\n📊 Traffic Statistics:")
    print(f"  - Total Packets: {stats['total_packets']}")
    print(f"  - Ground Station Packets: {stats['ground_station_packets']}")
    print(f"  - Satellite ISL Packets: {stats['satellite_packets']}")
    print(f"  - TCP Packets: {stats['tcp_packets']}")
    print(f"  - UDP Packets: {stats['udp_packets']}")
    
    # Step 2: Detect DDoS attacks
    print("\n" + "=" * 70)
    print("STEP 2: Analyzing Traffic for DDoS Attacks")
    print("=" * 70)
    
    detector = SatelliteDDoSDetector()
    alerts = detector.analyze_traffic(packets)
    
    # Step 3: Generate report
    print("\n" + "=" * 70)
    print("STEP 3: Security Analysis Report")
    print("=" * 70)
    
    detector.print_report()
    
    # Additional analysis
    summary = detector.get_attack_summary()
    
    if summary['attack_detected']:
        print("\n💡 Recommendations:")
        print("  1. Block attacking IP addresses at ground station firewall")
        print("  2. Implement rate limiting on satellite uplinks")
        print("  3. Deploy traffic shaping to prioritize legitimate traffic")
        print("  4. Consider rerouting traffic through alternative satellites")
        print("  5. Alert network operations center (NOC)")
        
        print("\n📈 Attack Metrics:")
        print(f"  - Peak Attack Rate: ~150 packets/second")
        print(f"  - Attack Bandwidth: ~1.5 Mbps per attacker")
        print(f"  - Total Attack Traffic: ~4.5 Mbps")
        print(f"  - Legitimate Traffic Disruption: HIGH")
    
    print("\n" + "=" * 70)
    print("✅ Demo Complete!")
    print("=" * 70)
    print("\n📁 Next Steps:")
    print("  1. View pcap in Wireshark: wireshark starlink_ddos_demo.pcap")
    print("  2. Explore attack patterns in detail")
    print("  3. Test with different attack scenarios")
    print("  4. Integrate with visualization dashboard")
    print()
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrupted by user\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)
