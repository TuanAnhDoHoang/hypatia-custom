"""
Security Analyzer - Analyzes network traffic for security threats
Monitors patterns, anomalies, and suspicious behavior
"""

from collections import defaultdict, deque
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


class SecurityAnalyzer:
    """Analyze network traffic for security threats and anomalies"""
    
    def __init__(self, time_window: int = 60):
        """
        Initialize security analyzer
        
        Args:
            time_window: Time window in seconds for analysis
        """
        self.time_window = time_window
        
        # Traffic statistics
        self.connection_tracker = defaultdict(lambda: {
            'count': 0,
            'first_seen': None,
            'last_seen': None,
            'ports': set(),
            'flags': []
        })
        
        # Port scan detection
        self.port_scan_tracker = defaultdict(lambda: {
            'ports': set(),
            'timestamps': deque(maxlen=100)
        })
        
        # SYN flood detection
        self.syn_tracker = defaultdict(lambda: deque(maxlen=100))
        
        # DNS query tracking
        self.dns_tracker = defaultdict(lambda: deque(maxlen=50))
        
        # Connection rate tracking
        self.connection_rate = deque(maxlen=1000)
        
        # Alerts
        self.alerts = []
        
    def analyze_packet(self, parsed_packet: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Analyze a parsed packet for security threats
        
        Args:
            parsed_packet: Parsed packet dictionary from PacketParser
            
        Returns:
            List of security alerts generated
        """
        alerts = []
        
        # Extract key information
        timestamp = datetime.fromisoformat(parsed_packet['timestamp'])
        
        # IP-based analysis
        if 'ip' in parsed_packet:
            src_ip = parsed_packet['ip']['src']
            dst_ip = parsed_packet['ip']['dst']
            
            # TCP analysis
            if 'tcp' in parsed_packet:
                tcp = parsed_packet['tcp']
                
                # Port scan detection
                port_scan_alert = self._detect_port_scan(src_ip, dst_ip, tcp['dport'], timestamp)
                if port_scan_alert:
                    alerts.append(port_scan_alert)
                
                # SYN flood detection
                if tcp['flags'].get('SYN') and not tcp['flags'].get('ACK'):
                    syn_flood_alert = self._detect_syn_flood(src_ip, dst_ip, timestamp)
                    if syn_flood_alert:
                        alerts.append(syn_flood_alert)
                
                # Track connection
                self._track_connection(src_ip, dst_ip, tcp['dport'], tcp['flags'], timestamp)
            
            # UDP analysis
            elif 'udp' in parsed_packet:
                udp = parsed_packet['udp']
                self._track_connection(src_ip, dst_ip, udp['dport'], {}, timestamp)
        
        # DNS analysis
        if 'dns' in parsed_packet:
            dns_alert = self._analyze_dns(parsed_packet['dns'], timestamp)
            if dns_alert:
                alerts.append(dns_alert)
        
        # ARP analysis
        if 'arp' in parsed_packet:
            arp_alert = self._analyze_arp(parsed_packet['arp'], timestamp)
            if arp_alert:
                alerts.append(arp_alert)
        
        # Store alerts
        self.alerts.extend(alerts)
        
        return alerts
    
    def _detect_port_scan(self, src_ip: str, dst_ip: str, port: int, timestamp: datetime) -> Optional[Dict[str, Any]]:
        """Detect port scanning activity"""
        key = f"{src_ip}->{dst_ip}"
        tracker = self.port_scan_tracker[key]
        
        tracker['ports'].add(port)
        tracker['timestamps'].append(timestamp)
        
        # Remove old timestamps
        cutoff = timestamp - timedelta(seconds=self.time_window)
        while tracker['timestamps'] and tracker['timestamps'][0] < cutoff:
            tracker['timestamps'].popleft()
        
        # Alert if scanning many ports in short time
        if len(tracker['ports']) > 20 and len(tracker['timestamps']) > 20:
            return {
                'type': 'port_scan',
                'severity': 'high',
                'timestamp': timestamp.isoformat(),
                'source': src_ip,
                'target': dst_ip,
                'description': f'Port scan detected: {src_ip} scanned {len(tracker["ports"])} ports on {dst_ip}',
                'details': {
                    'ports_scanned': len(tracker['ports']),
                    'time_window': self.time_window,
                    'sample_ports': list(tracker['ports'])[:10]
                }
            }
        
        return None
    
    def _detect_syn_flood(self, src_ip: str, dst_ip: str, timestamp: datetime) -> Optional[Dict[str, Any]]:
        """Detect SYN flood attack"""
        key = f"{src_ip}->{dst_ip}"
        tracker = self.syn_tracker[key]
        
        tracker.append(timestamp)
        
        # Remove old timestamps
        cutoff = timestamp - timedelta(seconds=10)
        while tracker and tracker[0] < cutoff:
            tracker.popleft()
        
        # Alert if too many SYN packets in short time
        if len(tracker) > 50:
            return {
                'type': 'syn_flood',
                'severity': 'critical',
                'timestamp': timestamp.isoformat(),
                'source': src_ip,
                'target': dst_ip,
                'description': f'Possible SYN flood: {len(tracker)} SYN packets in 10 seconds',
                'details': {
                    'syn_count': len(tracker),
                    'time_window': 10
                }
            }
        
        return None
    
    def _analyze_dns(self, dns: Dict[str, Any], timestamp: datetime) -> Optional[Dict[str, Any]]:
        """Analyze DNS queries for suspicious activity"""
        if not dns.get('questions'):
            return None
        
        for question in dns['questions']:
            domain = question['name']
            
            # Track DNS queries
            self.dns_tracker[domain].append(timestamp)
            
            # Remove old timestamps
            cutoff = timestamp - timedelta(seconds=60)
            while self.dns_tracker[domain] and self.dns_tracker[domain][0] < cutoff:
                self.dns_tracker[domain].popleft()
            
            # Detect DNS tunneling (excessive queries to same domain)
            if len(self.dns_tracker[domain]) > 30:
                return {
                    'type': 'dns_tunneling',
                    'severity': 'medium',
                    'timestamp': timestamp.isoformat(),
                    'description': f'Possible DNS tunneling detected for domain: {domain}',
                    'details': {
                        'domain': domain,
                        'query_count': len(self.dns_tracker[domain]),
                        'time_window': 60
                    }
                }
            
            # Detect suspicious domain patterns
            if len(domain) > 50 or domain.count('.') > 5:
                return {
                    'type': 'suspicious_domain',
                    'severity': 'low',
                    'timestamp': timestamp.isoformat(),
                    'description': f'Suspicious domain pattern: {domain}',
                    'details': {
                        'domain': domain,
                        'length': len(domain),
                        'subdomain_count': domain.count('.')
                    }
                }
        
        return None
    
    def _analyze_arp(self, arp: Dict[str, Any], timestamp: datetime) -> Optional[Dict[str, Any]]:
        """Analyze ARP packets for spoofing"""
        # Simple ARP spoofing detection (can be enhanced)
        if arp['operation'] == 'reply':
            # In production, maintain IP-MAC mapping and detect conflicts
            pass
        
        return None
    
    def _track_connection(self, src_ip: str, dst_ip: str, port: int, flags: Dict[str, bool], timestamp: datetime):
        """Track connection for statistics"""
        key = f"{src_ip}->{dst_ip}:{port}"
        conn = self.connection_tracker[key]
        
        conn['count'] += 1
        if not conn['first_seen']:
            conn['first_seen'] = timestamp
        conn['last_seen'] = timestamp
        conn['ports'].add(port)
        if flags:
            conn['flags'].append(flags)
        
        # Track connection rate
        self.connection_rate.append(timestamp)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get current security statistics"""
        now = datetime.now()
        cutoff = now - timedelta(seconds=60)
        
        # Calculate connections per minute
        recent_connections = sum(1 for ts in self.connection_rate if ts > cutoff)
        
        return {
            'total_connections': len(self.connection_tracker),
            'connections_per_minute': recent_connections,
            'total_alerts': len(self.alerts),
            'alert_breakdown': self._get_alert_breakdown(),
            'top_talkers': self._get_top_talkers(),
            'monitored_hosts': len(set(
                key.split('->')[0] for key in self.connection_tracker.keys()
            ))
        }
    
    def _get_alert_breakdown(self) -> Dict[str, int]:
        """Get breakdown of alerts by type"""
        breakdown = defaultdict(int)
        for alert in self.alerts:
            breakdown[alert['type']] += 1
        return dict(breakdown)
    
    def _get_top_talkers(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get most active IP addresses"""
        ip_stats = defaultdict(int)
        
        for key, conn in self.connection_tracker.items():
            src_ip = key.split('->')[0]
            ip_stats[src_ip] += conn['count']
        
        sorted_ips = sorted(ip_stats.items(), key=lambda x: x[1], reverse=True)[:limit]
        
        return [
            {'ip': ip, 'packet_count': count}
            for ip, count in sorted_ips
        ]
    
    def get_recent_alerts(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get most recent security alerts"""
        return self.alerts[-limit:]
    
    def clear_old_data(self, max_age_seconds: int = 3600):
        """Clear old tracking data to prevent memory bloat"""
        cutoff = datetime.now() - timedelta(seconds=max_age_seconds)
        
        # Clear old connections
        to_remove = []
        for key, conn in self.connection_tracker.items():
            if conn['last_seen'] and conn['last_seen'] < cutoff:
                to_remove.append(key)
        
        for key in to_remove:
            del self.connection_tracker[key]
        
        logger.info(f"Cleared {len(to_remove)} old connection records")


if __name__ == "__main__":
    # Test analyzer
    analyzer = SecurityAnalyzer()
    
    # Simulate port scan
    for port in range(1, 30):
        packet = {
            'timestamp': datetime.now().isoformat(),
            'ip': {'src': '192.168.1.100', 'dst': '192.168.1.1'},
            'tcp': {'sport': 50000, 'dport': port, 'flags': {'SYN': True, 'ACK': False}}
        }
        alerts = analyzer.analyze_packet(packet)
        if alerts:
            print(f"Alert: {alerts[0]['description']}")
    
    print("\nStatistics:")
    print(analyzer.get_statistics())
