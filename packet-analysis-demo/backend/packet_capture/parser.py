"""
Packet Parser - Extracts and formats packet information
Converts Scapy packets to JSON-serializable format
"""

from scapy.packet import Packet
from scapy.layers.inet import IP, TCP, UDP, ICMP
from scapy.layers.l2 import Ether, ARP
from scapy.layers.dns import DNS, DNSQR, DNSRR
from scapy.layers.http import HTTP, HTTPRequest, HTTPResponse
from datetime import datetime
from typing import Dict, Any, Optional
import json


class PacketParser:
    """Parse and extract information from network packets"""
    
    @staticmethod
    def parse(packet: Packet) -> Dict[str, Any]:
        """
        Parse packet into structured dictionary
        
        Args:
            packet: Scapy packet object
            
        Returns:
            Dictionary with packet information
        """
        parsed = {
            'timestamp': datetime.now().isoformat(),
            'length': len(packet),
            'layers': [],
            'summary': packet.summary(),
            'protocols': PacketParser._get_protocols(packet),
        }
        
        # Ethernet layer
        if packet.haslayer(Ether):
            parsed['ethernet'] = PacketParser._parse_ethernet(packet[Ether])
            parsed['layers'].append('Ethernet')
        
        # ARP layer
        if packet.haslayer(ARP):
            parsed['arp'] = PacketParser._parse_arp(packet[ARP])
            parsed['layers'].append('ARP')
        
        # IP layer
        if packet.haslayer(IP):
            parsed['ip'] = PacketParser._parse_ip(packet[IP])
            parsed['layers'].append('IP')
            
            # TCP layer
            if packet.haslayer(TCP):
                parsed['tcp'] = PacketParser._parse_tcp(packet[TCP])
                parsed['layers'].append('TCP')
            
            # UDP layer
            elif packet.haslayer(UDP):
                parsed['udp'] = PacketParser._parse_udp(packet[UDP])
                parsed['layers'].append('UDP')
            
            # ICMP layer
            elif packet.haslayer(ICMP):
                parsed['icmp'] = PacketParser._parse_icmp(packet[ICMP])
                parsed['layers'].append('ICMP')
        
        # DNS layer
        if packet.haslayer(DNS):
            parsed['dns'] = PacketParser._parse_dns(packet[DNS])
            parsed['layers'].append('DNS')
        
        # HTTP layer (if available)
        if packet.haslayer(HTTPRequest):
            parsed['http'] = PacketParser._parse_http_request(packet[HTTPRequest])
            parsed['layers'].append('HTTP')
        elif packet.haslayer(HTTPResponse):
            parsed['http'] = PacketParser._parse_http_response(packet[HTTPResponse])
            parsed['layers'].append('HTTP')
        
        # Raw payload
        if packet.haslayer('Raw'):
            parsed['payload'] = PacketParser._parse_payload(packet)
        
        return parsed
    
    @staticmethod
    def _get_protocols(packet: Packet) -> list:
        """Extract protocol names from packet"""
        protocols = []
        layer = packet
        while layer:
            protocols.append(layer.name)
            layer = layer.payload if hasattr(layer, 'payload') else None
        return protocols
    
    @staticmethod
    def _parse_ethernet(eth: Ether) -> Dict[str, str]:
        """Parse Ethernet layer"""
        return {
            'src': eth.src,
            'dst': eth.dst,
            'type': hex(eth.type)
        }
    
    @staticmethod
    def _parse_arp(arp: ARP) -> Dict[str, Any]:
        """Parse ARP layer"""
        return {
            'operation': 'request' if arp.op == 1 else 'reply',
            'hwsrc': arp.hwsrc,
            'psrc': arp.psrc,
            'hwdst': arp.hwdst,
            'pdst': arp.pdst
        }
    
    @staticmethod
    def _parse_ip(ip: IP) -> Dict[str, Any]:
        """Parse IP layer"""
        return {
            'version': ip.version,
            'src': ip.src,
            'dst': ip.dst,
            'ttl': ip.ttl,
            'protocol': ip.proto,
            'length': ip.len
        }
    
    @staticmethod
    def _parse_tcp(tcp: TCP) -> Dict[str, Any]:
        """Parse TCP layer"""
        return {
            'sport': tcp.sport,
            'dport': tcp.dport,
            'seq': tcp.seq,
            'ack': tcp.ack,
            'flags': PacketParser._get_tcp_flags(tcp),
            'window': tcp.window
        }
    
    @staticmethod
    def _get_tcp_flags(tcp: TCP) -> Dict[str, bool]:
        """Extract TCP flags"""
        return {
            'FIN': bool(tcp.flags & 0x01),
            'SYN': bool(tcp.flags & 0x02),
            'RST': bool(tcp.flags & 0x04),
            'PSH': bool(tcp.flags & 0x08),
            'ACK': bool(tcp.flags & 0x10),
            'URG': bool(tcp.flags & 0x20)
        }
    
    @staticmethod
    def _parse_udp(udp: UDP) -> Dict[str, int]:
        """Parse UDP layer"""
        return {
            'sport': udp.sport,
            'dport': udp.dport,
            'length': udp.len
        }
    
    @staticmethod
    def _parse_icmp(icmp: ICMP) -> Dict[str, Any]:
        """Parse ICMP layer"""
        return {
            'type': icmp.type,
            'code': icmp.code,
            'checksum': icmp.chksum
        }
    
    @staticmethod
    def _parse_dns(dns: DNS) -> Dict[str, Any]:
        """Parse DNS layer"""
        result = {
            'id': dns.id,
            'qr': dns.qr,  # 0=query, 1=response
            'opcode': dns.opcode,
            'questions': [],
            'answers': []
        }
        
        # Parse questions
        if dns.qd:
            for i in range(dns.qdcount):
                if dns.qd:
                    result['questions'].append({
                        'name': dns.qd.qname.decode() if isinstance(dns.qd.qname, bytes) else str(dns.qd.qname),
                        'type': dns.qd.qtype,
                        'class': dns.qd.qclass
                    })
        
        # Parse answers
        if dns.an:
            rr = dns.an
            while rr:
                result['answers'].append({
                    'name': rr.rrname.decode() if isinstance(rr.rrname, bytes) else str(rr.rrname),
                    'type': rr.type,
                    'data': str(rr.rdata)
                })
                rr = rr.payload if hasattr(rr, 'payload') else None
        
        return result
    
    @staticmethod
    def _parse_http_request(http: HTTPRequest) -> Dict[str, Any]:
        """Parse HTTP request"""
        return {
            'method': http.Method.decode() if hasattr(http, 'Method') else 'GET',
            'host': http.Host.decode() if hasattr(http, 'Host') else '',
            'path': http.Path.decode() if hasattr(http, 'Path') else '/'
        }
    
    @staticmethod
    def _parse_http_response(http: HTTPResponse) -> Dict[str, Any]:
        """Parse HTTP response"""
        return {
            'status_code': http.Status_Code.decode() if hasattr(http, 'Status_Code') else '',
            'reason': http.Reason_Phrase.decode() if hasattr(http, 'Reason_Phrase') else ''
        }
    
    @staticmethod
    def _parse_payload(packet: Packet) -> Dict[str, Any]:
        """Parse raw payload"""
        raw = packet['Raw'].load if packet.haslayer('Raw') else b''
        
        # Try to decode as UTF-8
        try:
            decoded = raw.decode('utf-8', errors='ignore')
            is_printable = all(c.isprintable() or c.isspace() for c in decoded)
        except:
            decoded = ''
            is_printable = False
        
        return {
            'length': len(raw),
            'hex': raw.hex()[:200],  # Limit hex output
            'ascii': decoded[:200] if is_printable else '',  # Limit ascii output
            'is_printable': is_printable
        }
    
    @staticmethod
    def to_json(packet: Packet) -> str:
        """Convert packet to JSON string"""
        parsed = PacketParser.parse(packet)
        return json.dumps(parsed, indent=2)
    
    @staticmethod
    def get_packet_info(packet: Packet) -> str:
        """Get human-readable packet info string"""
        info = []
        
        if packet.haslayer(IP):
            ip = packet[IP]
            info.append(f"{ip.src} → {ip.dst}")
        
        if packet.haslayer(TCP):
            tcp = packet[TCP]
            info.append(f"TCP {tcp.sport} → {tcp.dport}")
        elif packet.haslayer(UDP):
            udp = packet[UDP]
            info.append(f"UDP {udp.sport} → {udp.dport}")
        
        if packet.haslayer(DNS):
            dns = packet[DNS]
            if dns.qd:
                info.append(f"DNS Query: {dns.qd.qname.decode()}")
        
        return " | ".join(info) if info else packet.summary()


if __name__ == "__main__":
    # Test parser
    from scapy.all import IP, TCP, Raw
    
    test_packet = IP(src="192.168.1.1", dst="8.8.8.8")/TCP(sport=12345, dport=80)/Raw(load=b"GET / HTTP/1.1")
    
    print("Parsed packet:")
    print(PacketParser.to_json(test_packet))
    
    print("\nPacket info:")
    print(PacketParser.get_packet_info(test_packet))
