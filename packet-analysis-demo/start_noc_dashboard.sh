#!/bin/bash

# Starlink NOC Dashboard Startup Script

echo ""
echo "🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️"
echo "  STARLINK NOC DASHBOARD - STARTUP"
echo "🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️ 🛰️"
echo ""

# Check if pcap file exists
if [ ! -f "starlink_ddos_demo.pcap" ]; then
    echo "❌ Error: starlink_ddos_demo.pcap not found!"
    echo "💡 Run this first: python3 create_starlink_ddos_sim.py"
    exit 1
fi

echo "✅ Pcap file found: starlink_ddos_demo.pcap"
echo ""

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source ~/thucTap/leo/bin/activate

# Start backend server
echo "🚀 Starting backend server (port 8001)..."
cd backend
python3 noc_server.py &
BACKEND_PID=$!
cd ..

# Wait for backend to start
echo "⏳ Waiting for backend to initialize..."
sleep 3

# Check if backend is running
if ! curl -s http://localhost:8001/ > /dev/null; then
    echo "❌ Backend failed to start!"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

echo "✅ Backend server running on http://localhost:8001"
echo ""

# Start frontend
echo "🎨 Starting frontend dashboard (port 3001)..."
cd noc-dashboard
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "=" * 70
echo "✅ NOC Dashboard Started Successfully!"
echo "=" * 70
echo ""
echo "📊 Backend API:  http://localhost:8001"
echo "🎨 Frontend UI:  http://localhost:3001"
echo ""
echo "🔍 API Endpoints:"
echo "  - GET  /api/topology      - Network topology"
echo "  - GET  /api/summary       - Attack summary"
echo "  - GET  /api/state/{t}     - Network state at time t"
echo "  - WS   /ws/live           - Real-time streaming"
echo ""
echo "⚠️  Press Ctrl+C to stop all servers"
echo ""

# Wait for Ctrl+C
trap "echo ''; echo '🛑 Stopping servers...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo '✅ Servers stopped'; exit 0" INT

# Keep script running
wait
