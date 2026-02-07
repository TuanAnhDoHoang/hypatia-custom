"""
Intrusion Detection System - Rule-based detection engine
Matches packets against known attack signatures
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import re
import logging

logger = logging.getLogger(__name__)


class IntrusionDetector:
    """Rule-based intrusion detection system"""
    
    def __init__(self):
        """Initialize IDS with attack signatures"""
        self.signatures = self._load_signatures()
        self.detection_count = 0
        
    def _load_signatures(self) -> List[Dict[str, Any]]:
        """Load attack signatures"""
        return [
            # SQL Injection patterns
            {
                'id': 'SQL_INJECTION_1',
                'name': 'SQL Injection Attempt',
                'severity': 'high',
                'pattern': r"('|\"|;|--|\bOR\b|\bAND\b).*(\bSELECT\b|\bUNION\b|\bINSERT\b|\bDROP\b)",
                'flags': re.IGNORECASE,
                'layer': 'payload'
            },
            
            # XSS patterns
            {
                'id': 'XSS_1',
                'name': 'Cross-Site Scripting Attempt',
                'severity': 'medium',
                'pattern': r'<script[^>]*>.*?</script>|javascript:|onerror=|onload=',
                'flags': re.IGNORECASE,
                'layer': 'payload'
            },
            
            # Command injection
            {
                'id': 'CMD_INJECTION_1',
                'name': 'Command Injection Attempt',
                'severity': 'critical',
                'pattern': r'(\||;|`|\$\(|&&).*\b(cat|ls|wget|curl|nc|bash|sh|rm|chmod)\b',
                'flags': re.IGNORECASE,
                'layer': 'payload'
            },
            
            # Path traversal
            {
                'id': 'PATH_TRAVERSAL_1',
                'name': 'Path Traversal Attempt',
                'severity': 'medium',
                'pattern': r'\.\./|\.\.\%2[fF]|%2e%2e',
                'flags': 0,
                'layer': 'payload'
            },
            
            # Suspicious user agents
            {
                'id': 'SUSPICIOUS_UA_1',
                'name': 'Suspicious User Agent',
                'severity': 'low',
                'pattern': r'(sqlmap|nikto|nmap|masscan|metasploit|burp)',
                'flags': re.IGNORECASE,
                'layer': 'http'
            },
            
            # Brute force indicators
            {
                'id': 'BRUTE_FORCE_1',
                'name': 'Possible Brute Force',
                'severity': 'medium',
                'pattern': r'(admin|login|password|auth).*\b(failed|invalid|incorrect)\b',
                'flags': re.IGNORECASE,
                'layer': 'payload'
            }
        ]
    
    def detect(self, parsed_packet: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Check packet against all signatures
        
        Args:
            parsed_packet: Parsed packet dictionary
            
        Returns:
            List of matched signatures/alerts
        """
        alerts = []
        
        for signature in self.signatures:
            match = self._match_signature(parsed_packet, signature)
            if match:
                alert = self._create_alert(parsed_packet, signature, match)
                alerts.append(alert)
                self.detection_count += 1
        
        return alerts
    
    def _match_signature(self, packet: Dict[str, Any], signature: Dict[str, Any]) -> Optional[str]:
        """
        Match packet against a signature
        
        Args:
            packet: Parsed packet
            signature: Signature to match
            
        Returns:
            Matched string or None
        """
        layer = signature['layer']
        pattern = signature['pattern']
        flags = signature.get('flags', 0)
        
        # Extract content based on layer
        content = self._extract_content(packet, layer)
        if not content:
            return None
        
        # Match pattern
        try:
            match = re.search(pattern, content, flags)
            if match:
                return match.group(0)
        except Exception as e:
            logger.error(f"Pattern matching error: {e}")
        
        return None
    
    def _extract_content(self, packet: Dict[str, Any], layer: str) -> str:
        """Extract content from packet based on layer"""
        if layer == 'payload':
            if 'payload' in packet:
                return packet['payload'].get('ascii', '') + packet['payload'].get('hex', '')
            return ''
        
        elif layer == 'http':
            if 'http' in packet:
                http = packet['http']
                return f"{http.get('method', '')} {http.get('path', '')} {http.get('host', '')}"
            return ''
        
        elif layer == 'dns':
            if 'dns' in packet:
                questions = packet['dns'].get('questions', [])
                return ' '.join(q.get('name', '') for q in questions)
            return ''
        
        return ''
    
    def _create_alert(self, packet: Dict[str, Any], signature: Dict[str, Any], match: str) -> Dict[str, Any]:
        """Create alert from matched signature"""
        alert = {
            'type': 'intrusion_detection',
            'signature_id': signature['id'],
            'name': signature['name'],
            'severity': signature['severity'],
            'timestamp': packet.get('timestamp', datetime.now().isoformat()),
            'description': f"IDS Alert: {signature['name']}",
            'matched_content': match[:100],  # Limit matched content
            'details': {}
        }
        
        # Add source/dest if available
        if 'ip' in packet:
            alert['details']['source'] = packet['ip']['src']
            alert['details']['destination'] = packet['ip']['dst']
        
        # Add protocol info
        if 'tcp' in packet:
            alert['details']['protocol'] = 'TCP'
            alert['details']['port'] = packet['tcp']['dport']
        elif 'udp' in packet:
            alert['details']['protocol'] = 'UDP'
            alert['details']['port'] = packet['udp']['dport']
        
        return alert
    
    def add_signature(self, signature: Dict[str, Any]):
        """Add custom signature to IDS"""
        required_fields = ['id', 'name', 'severity', 'pattern', 'layer']
        
        if all(field in signature for field in required_fields):
            self.signatures.append(signature)
            logger.info(f"Added signature: {signature['id']}")
        else:
            logger.error(f"Invalid signature format: {signature}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get IDS statistics"""
        return {
            'total_signatures': len(self.signatures),
            'total_detections': self.detection_count,
            'signatures_by_severity': self._get_severity_breakdown()
        }
    
    def _get_severity_breakdown(self) -> Dict[str, int]:
        """Get breakdown of signatures by severity"""
        breakdown = {}
        for sig in self.signatures:
            severity = sig['severity']
            breakdown[severity] = breakdown.get(severity, 0) + 1
        return breakdown


if __name__ == "__main__":
    # Test IDS
    ids = IntrusionDetector()
    
    # Test SQL injection
    test_packet = {
        'timestamp': datetime.now().isoformat(),
        'ip': {'src': '192.168.1.100', 'dst': '192.168.1.1'},
        'tcp': {'sport': 50000, 'dport': 80},
        'payload': {
            'ascii': "GET /login?user=admin' OR '1'='1&pass=test HTTP/1.1",
            'hex': ''
        }
    }
    
    alerts = ids.detect(test_packet)
    if alerts:
        print("Detected attacks:")
        for alert in alerts:
            print(f"  - {alert['name']} ({alert['severity']})")
            print(f"    Matched: {alert['matched_content']}")
    
    print("\nIDS Statistics:")
    print(ids.get_statistics())
