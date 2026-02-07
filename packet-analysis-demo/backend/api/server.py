"""
FastAPI Server - REST API and WebSocket endpoints
Provides API for packet capture control and data access
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any, Optional
from datetime import datetime
import asyncio
import logging

from packet_capture.sniffer import PacketSniffer
from packet_capture.parser import PacketParser
from security.analyzer import SecurityAnalyzer
from security.detector import IntrusionDetector
from .websocket import WebSocketManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Network Security Monitor API",
    description="Real-time packet capture and security analysis",
    version="1.0.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
sniffer: Optional[PacketSniffer] = None
parser = PacketParser()
analyzer = SecurityAnalyzer()
detector = IntrusionDetector()
ws_manager = WebSocketManager()

# Packet history (in-memory, limited size)
packet_history: List[Dict[str, Any]] = []
MAX_HISTORY = 1000

# Capture state
capture_running = False
capture_task: Optional[asyncio.Task] = None


@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "name": "Network Security Monitor API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "interfaces": "/api/interfaces",
            "capture": "/api/capture",
            "packets": "/api/packets",
            "stats": "/api/stats",
            "alerts": "/api/alerts",
            "websocket": "/ws"
        }
    }


@app.get("/api/interfaces")
async def get_interfaces():
    """Get available network interfaces"""
    try:
        temp_sniffer = PacketSniffer()
        interfaces = temp_sniffer.get_available_interfaces()
        
        return {
            "interfaces": interfaces,
            "default": temp_sniffer.interface
        }
    except Exception as e:
        logger.error(f"Error getting interfaces: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/capture/start")
async def start_capture(
    background_tasks: BackgroundTasks,
    interface: Optional[str] = None,
    filter_str: str = ""
):
    """Start packet capture"""
    global sniffer, capture_running, capture_task
    
    if capture_running:
        return {"status": "already_running", "message": "Capture is already running"}
    
    try:
        # Initialize sniffer
        sniffer = PacketSniffer(interface=interface, filter_str=filter_str)
        sniffer.start()
        
        capture_running = True
        
        # Start background packet processing
        capture_task = asyncio.create_task(process_packets())
        
        logger.info(f"Capture started on {sniffer.interface}")
        
        return {
            "status": "started",
            "interface": sniffer.interface,
            "filter": filter_str,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error starting capture: {e}")
        capture_running = False
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/capture/stop")
async def stop_capture():
    """Stop packet capture"""
    global sniffer, capture_running, capture_task
    
    if not capture_running:
        return {"status": "not_running", "message": "Capture is not running"}
    
    try:
        capture_running = False
        
        if sniffer:
            sniffer.stop()
        
        if capture_task:
            capture_task.cancel()
            try:
                await capture_task
            except asyncio.CancelledError:
                pass
        
        logger.info("Capture stopped")
        
        return {
            "status": "stopped",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error stopping capture: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/capture/status")
async def get_capture_status():
    """Get current capture status"""
    if not sniffer:
        return {
            "running": False,
            "interface": None,
            "packet_count": 0
        }
    
    stats = sniffer.get_stats()
    
    return {
        "running": capture_running,
        "interface": stats['interface'],
        "packet_count": stats['packet_count'],
        "queue_size": stats['queue_size'],
        "filter": stats['filter']
    }


@app.get("/api/packets")
async def get_packets(limit: int = 100, offset: int = 0):
    """Get packet history"""
    try:
        start = max(0, len(packet_history) - offset - limit)
        end = len(packet_history) - offset
        
        packets = packet_history[start:end]
        
        return {
            "packets": packets,
            "total": len(packet_history),
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        logger.error(f"Error getting packets: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats")
async def get_statistics():
    """Get network statistics"""
    try:
        security_stats = analyzer.get_statistics()
        ids_stats = detector.get_statistics()
        
        # Protocol distribution
        protocol_dist = {}
        for packet in packet_history[-1000:]:  # Last 1000 packets
            for layer in packet.get('layers', []):
                protocol_dist[layer] = protocol_dist.get(layer, 0) + 1
        
        return {
            "total_packets": len(packet_history),
            "security": security_stats,
            "ids": ids_stats,
            "protocols": protocol_dist,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/alerts")
async def get_alerts(limit: int = 50):
    """Get security alerts"""
    try:
        recent_alerts = analyzer.get_recent_alerts(limit=limit)
        
        return {
            "alerts": recent_alerts,
            "total": len(analyzer.alerts),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await ws_manager.connect(websocket)
    
    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            logger.debug(f"Received WebSocket message: {data}")
            
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
        logger.info("WebSocket client disconnected")


async def process_packets():
    """Background task to process captured packets"""
    global packet_history
    
    logger.info("Starting packet processing task")
    
    try:
        while capture_running:
            if not sniffer:
                await asyncio.sleep(0.1)
                continue
            
            # Get packet from sniffer
            packet = sniffer.get_packet(timeout=0.5)
            
            if packet:
                # Parse packet
                parsed = parser.parse(packet)
                
                # Security analysis
                security_alerts = analyzer.analyze_packet(parsed)
                ids_alerts = detector.detect(parsed)
                
                all_alerts = security_alerts + ids_alerts
                
                # Add alerts to parsed packet
                if all_alerts:
                    parsed['alerts'] = all_alerts
                
                # Add to history
                packet_history.append(parsed)
                
                # Limit history size
                if len(packet_history) > MAX_HISTORY:
                    packet_history.pop(0)
                
                # Broadcast to WebSocket clients
                await ws_manager.broadcast({
                    'type': 'packet',
                    'data': parsed
                })
                
                # Broadcast alerts
                if all_alerts:
                    await ws_manager.broadcast({
                        'type': 'alerts',
                        'data': all_alerts
                    })
            
            await asyncio.sleep(0.01)  # Small delay to prevent CPU spinning
            
    except asyncio.CancelledError:
        logger.info("Packet processing task cancelled")
    except Exception as e:
        logger.error(f"Error in packet processing: {e}")


@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    logger.info("Network Security Monitor API started")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler"""
    global capture_running, sniffer
    
    logger.info("Shutting down...")
    
    if capture_running and sniffer:
        sniffer.stop()
    
    logger.info("Shutdown complete")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
