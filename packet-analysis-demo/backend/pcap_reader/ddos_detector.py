"""
LEO Satellite DDoS Detector
Detects DDoS attacks in satellite network traffic
"""

from typing import List, Dict, Any
from collections import defaultdict
from datetime import datetime

class SatelliteDDoSDetector:
    """Detects DDoS attacks on LEO satellite networks"""
    
    def __init__(self):
        self.alerts = []
        self.traffic_stats = defaultdict(lambda: {
            'packet_count': 0,
            'byte_count': 0,
            'syn_count': 0,
            'connections': set(),
        })
    
    def analyze_traffic(self, packets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze traffic for DDoS patterns"""
        print("\n🔍 Analyzing traffic for DDoS attacks...")
        
        # Group packets by time windows (1 second)
        time_windows = defaultdict(list)
        
        if not packets:
            return []
        
        # Get base time
        base_time = packets[0]['timestamp']
        
        for pkt in packets:
            window = int(pkt['timestamp'] - base_time)
            time_windows[window].append(pkt)
        
        # Analyze each time window
        for window_time, window_packets in sorted(time_windows.items()):
            self._analyze_window(window_time, window_packets)
        
        print(f"✅ Analysis complete. Found {len(self.alerts)} alerts")
        return self.alerts
    
    def _analyze_window(self, window_time: int, packets: List[Dict[str, Any]]):
        """Analyze a 1-second time window"""
        # Count packets per destination
        dst_stats = defaultdict(lambda: {
            'total': 0,
            'syn': 0,
            'sources': set(),
            'bytes': 0,
        })
        
        for pkt in packets:
            if not pkt['dst_ip']:
                continue
            
            dst = pkt['dst_ip']
            dst_stats[dst]['total'] += 1
            dst_stats[dst]['bytes'] += pkt['length']
            
            if pkt['src_ip']:
                dst_stats[dst]['sources'].add(pkt['src_ip'])
            
            # Count SYN packets (attack indicator)
            if pkt['tcp_flags'] and 'S' in str(pkt['tcp_flags']):
                dst_stats[dst]['syn'] += 1
        
        # Detect DDoS patterns
        for dst_ip, stats in dst_stats.items():
            # Threshold: >50 packets/sec to one destination
            if stats['total'] > 50:
                self._create_alert(
                    alert_type="DDoS_FLOODING",
                    severity="HIGH",
                    target=dst_ip,
                    window_time=window_time,
                    packet_count=stats['total'],
                    attacker_count=len(stats['sources']),
                    attackers=list(stats['sources']),
                    description=f"High packet rate detected: {stats['total']} pkt/s"
                )
            
            # SYN flood detection: >30 SYN packets/sec
            if stats['syn'] > 30:
                self._create_alert(
                    alert_type="SYN_FLOOD",
                    severity="CRITICAL",
                    target=dst_ip,
                    window_time=window_time,
                    packet_count=stats['syn'],
                    attacker_count=len(stats['sources']),
                    attackers=list(stats['sources']),
                    description=f"SYN flood attack: {stats['syn']} SYN pkt/s from {len(stats['sources'])} sources"
                )
    
    def _create_alert(self, **kwargs):
        """Create a security alert"""
        alert = {
            'timestamp': datetime.now().isoformat(),
            'window_time': kwargs.get('window_time', 0),
            **kwargs
        }
        self.alerts.append(alert)
    
    def get_attack_summary(self) -> Dict[str, Any]:
        """Get summary of detected attacks"""
        if not self.alerts:
            return {
                'total_alerts': 0,
                'attack_detected': False,
            }
        
        # Group by target
        targets = defaultdict(list)
        for alert in self.alerts:
            targets[alert['target']].append(alert)
        
        # Find main target
        main_target = max(targets.items(), key=lambda x: len(x[1]))
        
        # Get unique attackers
        all_attackers = set()
        for alert in self.alerts:
            all_attackers.update(alert.get('attackers', []))
        
        # Calculate attack duration
        if len(self.alerts) > 0:
            start_time = min(a['window_time'] for a in self.alerts)
            end_time = max(a['window_time'] for a in self.alerts)
            duration = end_time - start_time + 1
        else:
            start_time = end_time = duration = 0
        
        return {
            'total_alerts': len(self.alerts),
            'attack_detected': True,
            'main_target': main_target[0],
            'target_alert_count': len(main_target[1]),
            'unique_attackers': len(all_attackers),
            'attacker_ips': list(all_attackers),
            'attack_start': start_time,
            'attack_end': end_time,
            'attack_duration_seconds': duration,
            'severity_breakdown': self._get_severity_breakdown(),
        }
    
    def _get_severity_breakdown(self) -> Dict[str, int]:
        """Get count of alerts by severity"""
        breakdown = defaultdict(int)
        for alert in self.alerts:
            breakdown[alert['severity']] += 1
        return dict(breakdown)
    
    def print_report(self):
        """Print a detailed attack report"""
        summary = self.get_attack_summary()
        
        print("\n" + "=" * 70)
        print("  🛡️  LEO SATELLITE NETWORK - DDoS ATTACK REPORT")
        print("=" * 70)
        
        if not summary['attack_detected']:
            print("\n✅ No attacks detected")
            return
        
        print(f"\n🔴 ATTACK DETECTED!")
        print(f"\n📊 Attack Summary:")
        print(f"  - Total Alerts: {summary['total_alerts']}")
        print(f"  - Main Target: {summary['main_target']}")
        print(f"  - Unique Attackers: {summary['unique_attackers']}")
        print(f"  - Attack Duration: {summary['attack_duration_seconds']} seconds")
        print(f"  - Attack Window: {summary['attack_start']}s - {summary['attack_end']}s")
        
        print(f"\n🎯 Target Information:")
        print(f"  - IP Address: {summary['main_target']}")
        print(f"  - Alerts Triggered: {summary['target_alert_count']}")
        
        print(f"\n👥 Attackers ({summary['unique_attackers']}):")
        for ip in summary['attacker_ips']:
            print(f"  - {ip}")
        
        print(f"\n⚠️  Severity Breakdown:")
        for severity, count in summary['severity_breakdown'].items():
            print(f"  - {severity}: {count} alerts")
        
        print(f"\n📝 Sample Alerts:")
        for i, alert in enumerate(self.alerts[:5]):  # Show first 5
            print(f"\n  Alert #{i+1}:")
            print(f"    Type: {alert['alert_type']}")
            print(f"    Severity: {alert['severity']}")
            print(f"    Time: {alert['window_time']}s")
            print(f"    Description: {alert['description']}")
        
        if len(self.alerts) > 5:
            print(f"\n  ... and {len(self.alerts) - 5} more alerts")
        
        print("\n" + "=" * 70)

if __name__ == "__main__":
    # Test with sample data
    from pcap_reader import SatellitePcapReader
    
    print("🛰️  Testing Starlink DDoS Detection\n")
    
    # Load pcap
    reader = SatellitePcapReader("../../starlink_ddos_demo.pcap")
    packets = reader.analyze_all_packets()
    
    # Detect attacks
    detector = SatelliteDDoSDetector()
    alerts = detector.analyze_traffic(packets)
    
    # Print report
    detector.print_report()
