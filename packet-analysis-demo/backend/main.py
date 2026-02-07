"""
Main entry point for the Network Security Monitor backend
Run with: sudo python main.py (requires root for packet capture)
"""

import sys
import os
import uvicorn
import logging

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api.server import app

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Main entry point"""
    # Check if running as root (required for packet capture)
    if os.geteuid() != 0:
        logger.warning("=" * 60)
        logger.warning("WARNING: Not running as root!")
        logger.warning("Packet capture requires root privileges.")
        logger.warning("Please run with: sudo python main.py")
        logger.warning("=" * 60)
        print("\nContinuing anyway (API will work, but capture may fail)...\n")
    
    logger.info("Starting Network Security Monitor API Server")
    logger.info("API Documentation: http://localhost:8000/docs")
    logger.info("WebSocket endpoint: ws://localhost:8000/ws")
    
    # Run server
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        access_log=True
    )


if __name__ == "__main__":
    main()
