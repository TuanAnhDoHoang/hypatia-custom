# Network Security Monitor - Packet Analysis Demo

A real-time network security monitoring and packet analysis system with web-based dashboard.

## Features

- 🔍 **Real-time Packet Capture**: Capture network packets using Scapy
- 📊 **Live Dashboard**: Modern web interface with real-time updates via WebSocket
- 🛡️ **Security Analysis**: Intrusion detection with attack signatures
- 📈 **Statistics & Visualization**: Protocol distribution, packet rates, top talkers
- ⚠️ **Security Alerts**: Real-time alerts for suspicious activity
- 🎯 **Attack Detection**:
  - Port scanning
  - SYN flood attacks
  - DNS tunneling
  - SQL injection attempts
  - XSS attacks
  - Command injection
  - And more...

## Architecture

```
├── backend/          # Python backend (FastAPI + Scapy)
│   ├── packet_capture/   # Packet capture and parsing
│   ├── security/         # Security analysis and IDS
│   └── api/              # REST API and WebSocket
└── frontend/         # React frontend (Vite)
    ├── components/       # UI components
    └── services/         # API and WebSocket services
```

## Requirements

### Backend
- Python 3.8+
- Root/sudo privileges (for packet capture)
- Linux/macOS (Windows with limitations)

### Frontend
- Node.js 16+
- npm or yarn

## Installation

### 1. Backend Setup

```bash
cd backend

# Install dependencies (using existing venv at ~/thucTap/leo)
source ~/thucTap/leo/bin/activate
pip install -r requirements.txt
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install
```

## Usage

### Start Backend Server

```bash
cd backend

# Activate virtual environment
source ~/thucTap/leo/bin/activate

# Run with sudo (required for packet capture)
sudo ~/thucTap/leo/bin/python main.py
```

The API server will start at `http://localhost:8000`
- API Documentation: http://localhost:8000/docs
- WebSocket endpoint: ws://localhost:8000/ws

### Start Frontend

```bash
cd frontend

# Start development server
npm run dev
```

The web interface will be available at `http://localhost:3000`

## Usage Guide

1. **Select Network Interface**: Choose the network interface to capture packets from
2. **Set Filter (Optional)**: Use BPF filter syntax (e.g., `tcp port 80`, `host 192.168.1.1`)
3. **Start Capture**: Click "Start Capture" to begin monitoring
4. **View Real-time Data**:
   - Live packet feed with protocol details
   - Security alerts with severity levels
   - Network statistics and charts
5. **Stop Capture**: Click "Stop Capture" when done

## Security Features

### Intrusion Detection Signatures
- SQL Injection patterns
- Cross-Site Scripting (XSS)
- Command Injection
- Path Traversal
- Suspicious User Agents
- And more...

### Anomaly Detection
- Port scanning detection
- SYN flood detection
- DNS tunneling detection
- ARP spoofing detection
- Connection rate monitoring

## Demo Attack Scenarios

### Port Scan Detection
```bash
# Run nmap scan to trigger port scan alert
nmap -sS localhost
```

### Generate Test Traffic
```bash
# Generate HTTP traffic
curl http://example.com

# Generate DNS queries
nslookup google.com

# Ping test
ping -c 10 8.8.8.8
```

## API Endpoints

- `GET /api/interfaces` - List network interfaces
- `POST /api/capture/start` - Start packet capture
- `POST /api/capture/stop` - Stop packet capture
- `GET /api/capture/status` - Get capture status
- `GET /api/packets` - Get packet history
- `GET /api/stats` - Get network statistics
- `GET /api/alerts` - Get security alerts
- `WS /ws` - WebSocket for real-time updates

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **Scapy**: Packet manipulation and capture
- **Uvicorn**: ASGI server
- **WebSockets**: Real-time communication

### Frontend
- **React 18**: UI framework
- **Vite**: Build tool
- **Recharts**: Data visualization
- **Axios**: HTTP client

## Troubleshooting

### Permission Denied Error
```bash
# Run backend with sudo
sudo ~/thucTap/leo/bin/python main.py

# Or configure capabilities (Linux only)
sudo setcap cap_net_raw,cap_net_admin=eip ~/thucTap/leo/bin/python
```

### WebSocket Connection Failed
- Ensure backend is running
- Check if port 8000 is available
- Verify firewall settings

### No Packets Captured
- Ensure you have root privileges
- Check network interface is active
- Verify BPF filter syntax

## Future Enhancements

- [ ] Attack simulation tools
- [ ] Packet replay functionality
- [ ] Export reports (PDF, CSV)
- [ ] Machine learning-based anomaly detection
- [ ] Database persistence (PostgreSQL)
- [ ] Multi-user support
- [ ] Custom signature creation UI
- [ ] Network topology visualization

## License

MIT License - Educational and research purposes

## Disclaimer

This tool is for educational and research purposes only. Always ensure you have proper authorization before monitoring network traffic.
