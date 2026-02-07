# Starlink NOC Dashboard - Quick Start Guide

## 🎯 Mục đích

Dashboard giám sát mạng vệ tinh Starlink theo thời gian thực, phát hiện tấn công DDoS.

## 🚀 Cách chạy

### Option 1: Quick Start (Khuyến nghị)

```bash
cd /home/anhdoo/thucTap/hypatia/packet-analysis-demo
./start_noc_dashboard.sh
```

Sau đó mở browser: **http://localhost:3001**

### Option 2: Manual Start

**Terminal 1 - Backend:**
```bash
cd /home/anhdoo/thucTap/hypatia/packet-analysis-demo
source ~/thucTap/leo/bin/activate
cd backend
python3 noc_server.py
```

**Terminal 2 - Frontend:**
```bash
cd /home/anhdoo/thucTap/hypatia/packet-analysis-demo/noc-dashboard
npm run dev
```

Mở browser: **http://localhost:3001**

## 📊 Dashboard Features

### 1. Timeline Controller
- **Play/Pause**: Tự động replay từ 0-20 giây
- **Slider**: Kéo để xem bất kỳ thời điểm nào
- **Attack Window**: Vùng đỏ hiển thị khoảng thời gian tấn công (10-16s)

### 2. Ground Stations Status
Hiển thị 4 trạm mặt đất:
- **New York** (10.1.0.1) - Attacker
- **London** (10.1.0.2) - **TARGET** 🎯
- **Tokyo** (10.1.0.3) - Attacker
- **Sydney** (10.1.0.4) - Attacker

**Node Colors:**
- 🟢 Green: Healthy
- 🟡 Yellow: High traffic
- 🔴 Red: Under attack (với animation pulse)

**Stats cho mỗi node:**
- **IN**: Incoming packets/sec
- **OUT**: Outgoing packets/sec
- **TOTAL**: Total packets/sec

### 3. Security Alerts Panel
- Hiển thị alerts khi detect DDoS
- Alert types: `SYN_FLOOD`, `DDoS_FLOODING`
- Severity: `CRITICAL`, `HIGH`
- Chi tiết: Target, số attackers, description

### 4. Real-time Updates
- Dashboard tự động fetch network state mỗi giây
- Cập nhật stats của tất cả nodes
- Hiển thị alerts tương ứng với timeline

## 🎬 Kịch bản Demo

### T = 0-10s: Normal Traffic
- Tất cả nodes 🟢 green
- London nhận ~10 packets/sec từ New York
- Không có alerts

### T = 10-16s: DDoS Attack
- **London chuyển 🔴 RED** với animation pulse
- **3 attackers** (NY, Tokyo, Sydney) chuyển 🟡 yellow
- London nhận **150 packets/sec**
- Alert panel hiện:
  - `SYN_FLOOD - CRITICAL`
  - Target: 10.1.0.2
  - 3 attackers
  - Description: "SYN flood attack: 150 SYN pkt/s from 3 sources"

### T = 17-20s: Recovery
- Attack kết thúc
- Nodes trở lại 🟢 green
- Alerts biến mất

## 🔍 API Endpoints

Backend API chạy trên **http://localhost:8001**

### GET /api/topology
```json
{
  "ground_stations": [...],
  "satellites": [...],
  "duration": 20
}
```

### GET /api/summary
```json
{
  "attack_detected": true,
  "main_target": "10.1.0.2",
  "attackers": ["10.1.0.1", "10.1.0.3", "10.1.0.4"],
  "attack_window": {"start": 10, "end": 16}
}
```

### GET /api/state/{timestamp}
```json
{
  "timestamp": 10,
  "nodes": {
    "10.1.0.2": {
      "incoming": 150,
      "outgoing": 0,
      "status": "under_attack"
    }
  },
  "alerts": [...]
}
```

## 🛠️ Tech Stack

**Backend:**
- FastAPI (Python)
- Pcap Replayer Service
- Scapy for pcap parsing

**Frontend:**
- React 18
- Vite
- Axios for API calls
- CSS with cybersecurity theme

## 📝 Files Structure

```
packet-analysis-demo/
├── starlink_ddos_demo.pcap          # Pcap data
├── create_starlink_ddos_sim.py      # Pcap generator
├── start_noc_dashboard.sh           # Quick start script
├── backend/
│   ├── noc_server.py                # FastAPI server
│   ├── replay/
│   │   └── pcap_replayer.py         # Pcap replay service
│   └── pcap_reader/
│       ├── pcap_reader.py           # Pcap parser
│       └── ddos_detector.py         # DDoS detector
└── noc-dashboard/
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── Dashboard.jsx            # Main component
        ├── main.jsx
        └── index.css
```

## ⚠️ Troubleshooting

### Backend không start
```bash
# Check if pcap exists
ls -lh starlink_ddos_demo.pcap

# If not, generate it
python3 create_starlink_ddos_sim.py
```

### Frontend không connect
```bash
# Check backend is running
curl http://localhost:8001/api/summary

# Check port 3001 is free
lsof -i :3001
```

### Dependencies missing
```bash
# Backend
source ~/thucTap/leo/bin/activate
pip install fastapi uvicorn scapy

# Frontend
cd noc-dashboard
npm install
```

## 🎯 Next Steps

1. **3D Visualization**: Thêm Earth + satellites 3D với Three.js
2. **WebSocket**: Real-time streaming thay vì polling
3. **More Attacks**: Detect routing attacks, link disruption
4. **Hypatia Integration**: Dùng real ns-3 simulation data

---

**Status**: ✅ Fully Functional  
**Version**: 1.0  
**Last Updated**: 2026-02-02
