"""
Attack Signatures Database
Predefined attack patterns and signatures for detection
"""

from typing import Dict, List, Any


class AttackSignatures:
    """Database of known attack signatures and patterns"""
    
    @staticmethod
    def get_all_signatures() -> List[Dict[str, Any]]:
        """Get all attack signatures"""
        return [
            *AttackSignatures.get_web_attack_signatures(),
            *AttackSignatures.get_network_attack_signatures(),
            *AttackSignatures.get_malware_signatures()
        ]
    
    @staticmethod
    def get_web_attack_signatures() -> List[Dict[str, Any]]:
        """Web application attack signatures"""
        return [
            {
                'id': 'WEB_001',
                'name': 'SQL Injection - UNION Attack',
                'category': 'web',
                'severity': 'critical',
                'description': 'SQL injection using UNION operator',
                'indicators': ['UNION', 'SELECT', 'FROM'],
                'pattern': r'\bUNION\b.*\bSELECT\b',
                'mitigation': 'Use parameterized queries, input validation'
            },
            {
                'id': 'WEB_002',
                'name': 'XSS - Script Injection',
                'category': 'web',
                'severity': 'high',
                'description': 'Cross-site scripting attack',
                'indicators': ['<script>', 'javascript:', 'onerror='],
                'pattern': r'<script.*?>|javascript:|on\w+\s*=',
                'mitigation': 'Output encoding, CSP headers'
            },
            {
                'id': 'WEB_003',
                'name': 'Command Injection',
                'category': 'web',
                'severity': 'critical',
                'description': 'OS command injection attempt',
                'indicators': ['|', ';', '&&', '`', '$('],
                'pattern': r'[|;&`$]\s*(cat|ls|wget|curl|nc|bash)',
                'mitigation': 'Input validation, avoid shell execution'
            },
            {
                'id': 'WEB_004',
                'name': 'Local File Inclusion',
                'category': 'web',
                'severity': 'high',
                'description': 'Attempt to include local files',
                'indicators': ['../../../', '/etc/passwd', 'file://'],
                'pattern': r'(\.\./){3,}|/etc/passwd|file://',
                'mitigation': 'Whitelist allowed files, disable file inclusion'
            },
            {
                'id': 'WEB_005',
                'name': 'XML External Entity (XXE)',
                'category': 'web',
                'severity': 'high',
                'description': 'XXE injection attack',
                'indicators': ['<!ENTITY', 'SYSTEM', 'file://'],
                'pattern': r'<!ENTITY.*SYSTEM',
                'mitigation': 'Disable external entity processing'
            }
        ]
    
    @staticmethod
    def get_network_attack_signatures() -> List[Dict[str, Any]]:
        """Network-level attack signatures"""
        return [
            {
                'id': 'NET_001',
                'name': 'Port Scan - SYN Scan',
                'category': 'network',
                'severity': 'medium',
                'description': 'TCP SYN port scanning',
                'indicators': ['Multiple SYN packets', 'Sequential ports'],
                'detection_logic': 'Multiple SYN packets to different ports from same source',
                'mitigation': 'Firewall rules, rate limiting'
            },
            {
                'id': 'NET_002',
                'name': 'SYN Flood Attack',
                'category': 'network',
                'severity': 'critical',
                'description': 'TCP SYN flood DoS attack',
                'indicators': ['High SYN rate', 'No ACK responses'],
                'detection_logic': '>50 SYN packets per second from single source',
                'mitigation': 'SYN cookies, rate limiting, firewall'
            },
            {
                'id': 'NET_003',
                'name': 'ARP Spoofing',
                'category': 'network',
                'severity': 'high',
                'description': 'ARP cache poisoning attack',
                'indicators': ['Duplicate IP-MAC mappings', 'Gratuitous ARP'],
                'detection_logic': 'Same IP with different MAC addresses',
                'mitigation': 'Static ARP entries, DAI (Dynamic ARP Inspection)'
            },
            {
                'id': 'NET_004',
                'name': 'DNS Tunneling',
                'category': 'network',
                'severity': 'medium',
                'description': 'Data exfiltration via DNS',
                'indicators': ['Excessive DNS queries', 'Long domain names'],
                'detection_logic': '>30 queries to same domain in 60 seconds',
                'mitigation': 'DNS query monitoring, domain whitelisting'
            },
            {
                'id': 'NET_005',
                'name': 'ICMP Flood',
                'category': 'network',
                'severity': 'medium',
                'description': 'ICMP flood DoS attack',
                'indicators': ['High ICMP packet rate'],
                'detection_logic': '>100 ICMP packets per second',
                'mitigation': 'Rate limiting, ICMP filtering'
            }
        ]
    
    @staticmethod
    def get_malware_signatures() -> List[Dict[str, Any]]:
        """Malware and exploit signatures"""
        return [
            {
                'id': 'MAL_001',
                'name': 'Reverse Shell Connection',
                'category': 'malware',
                'severity': 'critical',
                'description': 'Outbound reverse shell connection',
                'indicators': ['nc -e', 'bash -i', '/bin/sh'],
                'pattern': r'nc\s+-e|bash\s+-i|/bin/sh',
                'mitigation': 'Egress filtering, endpoint protection'
            },
            {
                'id': 'MAL_002',
                'name': 'Suspicious User Agent',
                'category': 'malware',
                'severity': 'low',
                'description': 'Known attack tool user agent',
                'indicators': ['sqlmap', 'nikto', 'metasploit'],
                'pattern': r'(sqlmap|nikto|metasploit|burp|nmap)',
                'mitigation': 'User agent filtering, WAF'
            },
            {
                'id': 'MAL_003',
                'name': 'Cryptocurrency Mining',
                'category': 'malware',
                'severity': 'medium',
                'description': 'Cryptocurrency mining activity',
                'indicators': ['stratum+tcp', 'mining pool domains'],
                'pattern': r'stratum\+tcp://|pool\.|mining',
                'mitigation': 'Domain blacklisting, traffic monitoring'
            }
        ]
    
    @staticmethod
    def get_signature_by_id(signature_id: str) -> Dict[str, Any]:
        """Get specific signature by ID"""
        all_sigs = AttackSignatures.get_all_signatures()
        for sig in all_sigs:
            if sig['id'] == signature_id:
                return sig
        return {}
    
    @staticmethod
    def get_signatures_by_category(category: str) -> List[Dict[str, Any]]:
        """Get signatures filtered by category"""
        all_sigs = AttackSignatures.get_all_signatures()
        return [sig for sig in all_sigs if sig.get('category') == category]
    
    @staticmethod
    def get_signatures_by_severity(severity: str) -> List[Dict[str, Any]]:
        """Get signatures filtered by severity"""
        all_sigs = AttackSignatures.get_all_signatures()
        return [sig for sig in all_sigs if sig.get('severity') == severity]
    
    @staticmethod
    def get_statistics() -> Dict[str, Any]:
        """Get signature database statistics"""
        all_sigs = AttackSignatures.get_all_signatures()
        
        categories = {}
        severities = {}
        
        for sig in all_sigs:
            cat = sig.get('category', 'unknown')
            sev = sig.get('severity', 'unknown')
            
            categories[cat] = categories.get(cat, 0) + 1
            severities[sev] = severities.get(sev, 0) + 1
        
        return {
            'total_signatures': len(all_sigs),
            'by_category': categories,
            'by_severity': severities
        }


if __name__ == "__main__":
    # Test signatures
    print("Attack Signature Database")
    print("=" * 50)
    
    stats = AttackSignatures.get_statistics()
    print(f"\nTotal Signatures: {stats['total_signatures']}")
    print(f"\nBy Category: {stats['by_category']}")
    print(f"By Severity: {stats['by_severity']}")
    
    print("\n\nCritical Signatures:")
    critical = AttackSignatures.get_signatures_by_severity('critical')
    for sig in critical:
        print(f"  [{sig['id']}] {sig['name']}")
        print(f"    Category: {sig['category']}")
        print(f"    Description: {sig['description']}")
        print()
