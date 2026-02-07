#!/usr/bin/env python3
"""
Demo Traffic Generator - Creates synthetic network traffic for testing
Run this script to generate various types of network traffic and trigger security alerts
"""

import time
import random
from scapy.all import IP, TCP, UDP, ICMP, DNS, DNSQR, send, sr1
import sys

def print_banner():
    print("=" * 60)
    print("  Network Security Monitor - Demo Traffic Generator")
    print("=" * 60)
    print()

def generate_normal_traffic():
    """Generate normal network traffic"""
    print("[+] Generating normal traffic...")
    
    # ICMP ping
    print("  - Sending ICMP ping to 8.8.8.8")
    send(IP(dst="8.8.8.8")/ICMP(), verbose=0)
    
    # DNS query
    print("  - Sending DNS query")
    send(IP(dst="8.8.8.8")/UDP(dport=53)/DNS(rd=1, qd=DNSQR(qname="google.com")), verbose=0)
    
    # TCP SYN to common ports
    print("  - Sending TCP SYN packets")
    for port in [80, 443]:
        send(IP(dst="8.8.8.8")/TCP(dport=port, flags="S"), verbose=0)
    
    time.sleep(1)

def simulate_port_scan():
    """Simulate port scanning attack"""
    print("\n[!] Simulating PORT SCAN attack...")
    print("  - Scanning ports 1-30 on localhost")
    
    for port in range(1, 31):
        send(IP(dst="127.0.0.1")/TCP(dport=port, flags="S"), verbose=0)
        time.sleep(0.05)
    
    print("  ✓ Port scan completed - Should trigger alert!")

def simulate_syn_flood():
    """Simulate SYN flood attack"""
    print("\n[!] Simulating SYN FLOOD attack...")
    print("  - Sending 60 SYN packets rapidly")
    
    for i in range(60):
        send(IP(dst="127.0.0.1")/TCP(dport=80, flags="S", sport=random.randint(1024, 65535)), verbose=0)
        time.sleep(0.01)
    
    print("  ✓ SYN flood completed - Should trigger alert!")

def simulate_dns_tunneling():
    """Simulate DNS tunneling attack"""
    print("\n[!] Simulating DNS TUNNELING attack...")
    print("  - Sending excessive DNS queries")
    
    for i in range(35):
        domain = f"data{i}.suspicious-domain.com"
        send(IP(dst="8.8.8.8")/UDP(dport=53)/DNS(rd=1, qd=DNSQR(qname=domain)), verbose=0)
        time.sleep(0.05)
    
    print("  ✓ DNS tunneling completed - Should trigger alert!")

def simulate_suspicious_payload():
    """Simulate packets with suspicious payloads"""
    print("\n[!] Simulating SUSPICIOUS PAYLOADS...")
    
    # SQL Injection attempt
    print("  - SQL injection payload")
    payload = b"GET /login?user=admin' OR '1'='1&pass=test HTTP/1.1\r\n"
    send(IP(dst="127.0.0.1")/TCP(dport=80, flags="PA")/payload, verbose=0)
    
    # XSS attempt
    print("  - XSS payload")
    payload = b"GET /search?q=<script>alert('xss')</script> HTTP/1.1\r\n"
    send(IP(dst="127.0.0.1")/TCP(dport=80, flags="PA")/payload, verbose=0)
    
    # Command injection
    print("  - Command injection payload")
    payload = b"GET /exec?cmd=ls;cat /etc/passwd HTTP/1.1\r\n"
    send(IP(dst="127.0.0.1")/TCP(dport=80, flags="PA")/payload, verbose=0)
    
    time.sleep(1)
    print("  ✓ Suspicious payloads sent - Should trigger IDS alerts!")

def main():
    print_banner()
    
    if len(sys.argv) > 1:
        attack_type = sys.argv[1]
        
        if attack_type == "normal":
            generate_normal_traffic()
        elif attack_type == "portscan":
            simulate_port_scan()
        elif attack_type == "synflood":
            simulate_syn_flood()
        elif attack_type == "dnstunnel":
            simulate_dns_tunneling()
        elif attack_type == "payload":
            simulate_suspicious_payload()
        elif attack_type == "all":
            print("Running all attack simulations...\n")
            generate_normal_traffic()
            time.sleep(2)
            simulate_port_scan()
            time.sleep(2)
            simulate_syn_flood()
            time.sleep(2)
            simulate_dns_tunneling()
            time.sleep(2)
            simulate_suspicious_payload()
        else:
            print(f"Unknown attack type: {attack_type}")
            print_usage()
    else:
        print_usage()

def print_usage():
    print("Usage: sudo python demo_traffic.py [attack_type]")
    print("\nAttack types:")
    print("  normal      - Generate normal network traffic")
    print("  portscan    - Simulate port scanning")
    print("  synflood    - Simulate SYN flood attack")
    print("  dnstunnel   - Simulate DNS tunneling")
    print("  payload     - Simulate suspicious payloads (SQL injection, XSS, etc.)")
    print("  all         - Run all attack simulations")
    print("\nExample:")
    print("  sudo python demo_traffic.py all")
    print("\nNote: Requires root/sudo privileges")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[!] Interrupted by user")
    except PermissionError:
        print("\n[ERROR] Permission denied! Run with sudo:")
        print("  sudo python demo_traffic.py all")
