"""
NOC Dashboard FastAPI Server
Provides REST API and WebSocket for Starlink network monitoring
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from replay.pcap_replayer import PcapReplayer
from hypatia.hypatia_loader import HypatiaDataLoader

app = FastAPI(title="Starlink NOC Dashboard API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
PCAP_FILE = os.path.join(os.path.dirname(__file__), "../starlink_ddos_demo.pcap")
HYPATIA_DATA_DIR = "/home/anhdoo/thucTap/hypatia/paper/satellite_networks_state/gen_data/starlink_550_isls_plus_grid_ground_stations_top_100_algorithm_free_one_only_over_isls"

replayer = None
hypatia_loader = None

@app.on_event("startup")
async def startup_event():
    """Initialize pcap replayer and Hypatia data on startup"""
    global replayer, hypatia_loader
    
    print(f"🚀 Starting NOC Dashboard Server...")
    
    # Load pcap replayer
    print(f"📂 Loading pcap: {PCAP_FILE}")
    replayer = PcapReplayer(PCAP_FILE)
    
    # Load Hypatia constellation data
    print(f"🛰️  Loading Hypatia constellation data...")
    try:
        hypatia_loader = HypatiaDataLoader(HYPATIA_DATA_DIR)
        hypatia_loader.load_all()
    except Exception as e:
        print(f"⚠️  Warning: Could not load Hypatia data: {e}")
        print(f"   Dashboard will use mock satellite data")
        hypatia_loader = None
    
    print(f"✅ Server ready!")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Starlink NOC Dashboard API",
        "version": "1.0",
        "status": "online"
    }

@app.get("/api/topology")
async def get_topology():
    """Get network topology (ground stations + satellites) - REAL DATA from Hypatia"""
    if not replayer:
        return JSONResponse(
            status_code=503,
            content={"error": "Replayer not initialized"}
        )
    
    # Use Hypatia data if available, otherwise fall back to mock
    if hypatia_loader:
        import time
        topology = hypatia_loader.get_topology_at_time(time.time())
        topology['duration'] = replayer.duration
        topology['data_source'] = 'hypatia'  # Indicate real data
    else:
        topology = replayer.get_topology()
        topology['data_source'] = 'mock'  # Indicate mock data
    
    return topology

@app.get("/api/summary")
async def get_summary():
    """Get overall attack summary"""
    if not replayer:
        return JSONResponse(
            status_code=503,
            content={"error": "Replayer not initialized"}
        )
    
    summary = replayer.get_summary()
    return summary

@app.get("/api/state/{timestamp}")
async def get_state(timestamp: int):
    """Get network state at specific timestamp"""
    if not replayer:
        return JSONResponse(
            status_code=503,
            content={"error": "Replayer not initialized"}
        )
    
    if timestamp < 0 or timestamp > replayer.duration:
        return JSONResponse(
            status_code=400,
            content={"error": f"Timestamp must be between 0 and {replayer.duration}"}
        )
    
    state = replayer.get_network_state(timestamp)
    return state

@app.websocket("/ws/live")
async def websocket_live(websocket: WebSocket):
    """WebSocket endpoint for real-time network state streaming"""
    await websocket.accept()
    
    try:
        print(f"🔌 WebSocket client connected")
        
        # Send initial topology
        topology = replayer.get_topology()
        await websocket.send_json({
            "type": "topology",
            "data": topology
        })
        
        # Send summary
        summary = replayer.get_summary()
        await websocket.send_json({
            "type": "summary",
            "data": summary
        })
        
        # Stream network states
        for t in range(replayer.duration + 1):
            state = replayer.get_network_state(t)
            
            await websocket.send_json({
                "type": "state",
                "data": state
            })
            
            # Wait 1 second between updates (real-time simulation)
            await asyncio.sleep(1)
        
        # Send completion message
        await websocket.send_json({
            "type": "complete",
            "data": {"message": "Replay complete"}
        })
        
        print(f"✅ WebSocket replay complete")
        
    except WebSocketDisconnect:
        print(f"🔌 WebSocket client disconnected")
    except Exception as e:
        print(f"❌ WebSocket error: {e}")
        try:
            await websocket.close()
        except:
            pass

@app.websocket("/ws/replay")
async def websocket_replay(websocket: WebSocket):
    """WebSocket endpoint for controlled replay (client controls speed)"""
    await websocket.accept()
    
    try:
        print(f"🔌 WebSocket replay client connected")
        
        # Send initial data
        topology = replayer.get_topology()
        await websocket.send_json({
            "type": "topology",
            "data": topology
        })
        
        # Wait for client commands
        while True:
            message = await websocket.receive_json()
            command = message.get("command")
            
            if command == "get_state":
                timestamp = message.get("timestamp", 0)
                state = replayer.get_network_state(timestamp)
                await websocket.send_json({
                    "type": "state",
                    "data": state
                })
            
            elif command == "get_summary":
                summary = replayer.get_summary()
                await websocket.send_json({
                    "type": "summary",
                    "data": summary
                })
            
            elif command == "close":
                break
        
        await websocket.close()
        print(f"✅ WebSocket replay client closed")
        
    except WebSocketDisconnect:
        print(f"🔌 WebSocket replay client disconnected")
    except Exception as e:
        print(f"❌ WebSocket replay error: {e}")

if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "🛰️ " * 25)
    print("  STARLINK NOC DASHBOARD SERVER")
    print("🛰️ " * 25 + "\n")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8001,
        log_level="info"
    )
