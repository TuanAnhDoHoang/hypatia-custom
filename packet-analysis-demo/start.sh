#!/bin/bash

# Quick Start Script for Network Security Monitor
# This script helps you start both backend and frontend easily

echo "=================================="
echo "Network Security Monitor"
echo "Quick Start Script"
echo "=================================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "⚠️  WARNING: This script should be run with sudo for packet capture to work"
    echo "   Run: sudo ./start.sh"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Function to start backend
start_backend() {
    echo "🚀 Starting Backend Server..."
    cd backend
    
    # Activate virtual environment and run
    source ~/thucTap/leo/bin/activate
    python main.py &
    BACKEND_PID=$!
    
    echo "   Backend PID: $BACKEND_PID"
    echo "   API: http://localhost:8000"
    echo "   Docs: http://localhost:8000/docs"
    echo ""
    
    cd ..
}

# Function to start frontend
start_frontend() {
    echo "🎨 Starting Frontend Dashboard..."
    cd frontend
    
    npm run dev &
    FRONTEND_PID=$!
    
    echo "   Frontend PID: $FRONTEND_PID"
    echo "   Dashboard: http://localhost:3000"
    echo ""
    
    cd ..
}

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down..."
    
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
        echo "   Stopped backend"
    fi
    
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
        echo "   Stopped frontend"
    fi
    
    echo "✅ Shutdown complete"
    exit 0
}

# Set trap to cleanup on Ctrl+C
trap cleanup SIGINT SIGTERM

# Start services
start_backend
sleep 3
start_frontend

echo "=================================="
echo "✅ System is running!"
echo "=================================="
echo ""
echo "📊 Open Dashboard: http://localhost:3000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for user interrupt
wait
