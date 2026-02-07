"""
Packet Sniffer - Core packet capture engine using Scapy
Captures network packets in real-time with filtering support
"""

import threading
import queue
from typing import Optional, Callable, List
from scapy.all import sniff, get_if_list, conf
from scapy.packet import Packet
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PacketSniffer:
    """Real-time packet capture engine with thread-safe queue"""
    
    def __init__(self, interface: Optional[str] = None, filter_str: str = ""):
        """
        Initialize packet sniffer
        
        Args:
            interface: Network interface to capture on (None = auto-detect)
            filter_str: BPF filter string (e.g., "tcp port 80")
        """
        self.interface = interface or self._get_default_interface()
        self.filter_str = filter_str
        self.packet_queue = queue.Queue(maxsize=1000)
        self.is_running = False
        self.capture_thread = None
        self.packet_count = 0
        
        logger.info(f"PacketSniffer initialized on interface: {self.interface}")
    
    def _get_default_interface(self) -> str:
        """Auto-detect active network interface"""
        interfaces = get_if_list()
        
        # Prefer non-loopback interfaces
        for iface in interfaces:
            if iface != 'lo' and not iface.startswith('docker'):
                logger.info(f"Auto-detected interface: {iface}")
                return iface
        
        # Fallback to loopback for testing
        logger.warning("No active interface found, using loopback (lo)")
        return 'lo'
    
    def _packet_handler(self, packet: Packet):
        """Internal packet handler - adds packets to queue"""
        try:
            if not self.packet_queue.full():
                self.packet_queue.put(packet, block=False)
                self.packet_count += 1
            else:
                logger.warning("Packet queue full, dropping packet")
        except queue.Full:
            pass
    
    def start(self, count: int = 0, timeout: Optional[int] = None):
        """
        Start packet capture in background thread
        
        Args:
            count: Number of packets to capture (0 = infinite)
            timeout: Capture timeout in seconds (None = no timeout)
        """
        if self.is_running:
            logger.warning("Sniffer already running")
            return
        
        self.is_running = True
        
        def capture_loop():
            try:
                logger.info(f"Starting capture on {self.interface} with filter: '{self.filter_str}'")
                sniff(
                    iface=self.interface,
                    prn=self._packet_handler,
                    filter=self.filter_str,
                    count=count,
                    timeout=timeout,
                    store=False,
                    stop_filter=lambda x: not self.is_running
                )
            except PermissionError:
                logger.error("Permission denied! Run with sudo or configure capabilities")
                self.is_running = False
            except Exception as e:
                logger.error(f"Capture error: {e}")
                self.is_running = False
        
        self.capture_thread = threading.Thread(target=capture_loop, daemon=True)
        self.capture_thread.start()
        logger.info("Capture thread started")
    
    def stop(self):
        """Stop packet capture"""
        if not self.is_running:
            return
        
        logger.info("Stopping packet capture...")
        self.is_running = False
        
        if self.capture_thread:
            self.capture_thread.join(timeout=2)
        
        logger.info(f"Capture stopped. Total packets: {self.packet_count}")
    
    def get_packet(self, timeout: float = 1.0) -> Optional[Packet]:
        """
        Get next packet from queue
        
        Args:
            timeout: Wait timeout in seconds
            
        Returns:
            Packet object or None if queue empty
        """
        try:
            return self.packet_queue.get(timeout=timeout)
        except queue.Empty:
            return None
    
    def get_available_interfaces(self) -> List[str]:
        """Get list of available network interfaces"""
        return get_if_list()
    
    def get_stats(self) -> dict:
        """Get capture statistics"""
        return {
            'interface': self.interface,
            'is_running': self.is_running,
            'packet_count': self.packet_count,
            'queue_size': self.packet_queue.qsize(),
            'filter': self.filter_str
        }


if __name__ == "__main__":
    # Test the sniffer
    print("Available interfaces:", PacketSniffer().get_available_interfaces())
    
    sniffer = PacketSniffer(filter_str="")
    print(f"Starting capture on {sniffer.interface}...")
    
    sniffer.start(count=10)
    
    # Read packets
    for i in range(10):
        pkt = sniffer.get_packet(timeout=5)
        if pkt:
            print(f"Packet {i+1}: {pkt.summary()}")
    
    sniffer.stop()
