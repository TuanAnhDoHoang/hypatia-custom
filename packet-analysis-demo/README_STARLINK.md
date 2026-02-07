# LEO Satellite Network Security Monitor - Starlink DDoS Detection

Hệ thống giám sát bảo mật mạng vệ tinh LEO với khả năng phát hiện tấn công DDoS trên constellation Starlink.

## 🎯 Tính năng

- ✅ **Phát hiện DDoS**: Phát hiện tấn công SYN flood và traffic flooding
- ✅ **Phân tích Starlink**: Hiểu traffic giữa ground stations và satellites
- ✅ **Báo cáo chi tiết**: Xác định attackers, targets, và metrics
- ✅ **Demo hoàn chỉnh**: Pcap generator + detector + reporting

## 📋 Kịch bản tấn công

**Constellation**: Starlink-550 (72 satellites)  
**Ground Stations**: 4 (New York, London, Tokyo, Sydney)  
**Attack Type**: Distributed Denial of Service (SYN Flood)  
**Target**: London Ground Station (10.1.0.2)  
**Attackers**: New York, Tokyo, Sydney  
**Attack Rate**: 1500 packets/second (500 pkt/s × 3 attackers)  
**Duration**: 20 seconds (10s-30s)

## 🚀 Cách sử dụng

### 1. Tạo pcap file với DDoS attack

```bash
cd /home/anhdoo/thucTap/hypatia/packet-analysis-demo
source ~/thucTap/leo/bin/activate
python3 create_starlink_ddos_sim.py
```

**Output**: `starlink_ddos_demo.pcap` (1.5 MB, 1299 packets)

### 2. Chạy DDoS detection demo

```bash
python3 demo_starlink_ddos.py
```

**Kết quả mong đợi**:
- Phát hiện 14 alerts (7 HIGH, 7 CRITICAL)
- Xác định 3 attackers
- Target: London (10.1.0.2)
- Attack window: 10-16 seconds

### 3. Phân tích với Wireshark (Optional)

```bash
wireshark starlink_ddos_demo.pcap
```

**Wireshark filters hữu ích**:
- Attack traffic: `ip.dst == 10.1.0.2 && tcp.flags.syn == 1`
- Normal traffic: `ip.dst == 10.1.0.2 && tcp.flags.syn == 0`
- ISL traffic: `ip.src matches "10.2.*"`

## 📊 Kết quả phát hiện

```
🔴 ATTACK DETECTED!

📊 Attack Summary:
  - Total Alerts: 14
  - Main Target: 10.1.0.2 (London)
  - Unique Attackers: 3
  - Attack Duration: 7 seconds

👥 Attackers:
  - 10.1.0.1 (New York)
  - 10.1.0.3 (Tokyo)
  - 10.1.0.4 (Sydney)

⚠️  Severity Breakdown:
  - HIGH: 7 alerts (DDoS Flooding)
  - CRITICAL: 7 alerts (SYN Flood)
```

## 🏗️ Cấu trúc dự án

```
packet-analysis-demo/
├── create_starlink_ddos_sim.py      # Tạo pcap với DDoS attack
├── demo_starlink_ddos.py            # Demo script chính
├── starlink_ddos_demo.pcap          # Pcap file (1.5 MB)
└── backend/
    └── pcap_reader/
        ├── pcap_reader.py           # Đọc và parse pcap
        └── ddos_detector.py         # Phát hiện DDoS
```

## 🔍 Chi tiết kỹ thuật

### IP Addressing
- **Ground Stations**: `10.1.0.x`
- **Satellites**: `10.2.orbit.sat`

### Detection Thresholds
- **DDoS Flooding**: >50 packets/sec → HIGH alert
- **SYN Flood**: >30 SYN packets/sec → CRITICAL alert
- **Time Window**: 1 second

### Attack Metrics
- **Peak Rate**: 150 packets/second
- **Bandwidth**: ~4.5 Mbps total
- **Packet Size**: 1400 bytes
- **Protocol**: TCP SYN flood

## 💡 Khuyến nghị phòng thủ

Khi phát hiện DDoS attack:

1. **Block attackers** tại ground station firewall
2. **Rate limiting** trên satellite uplinks
3. **Traffic shaping** để ưu tiên traffic hợp lệ
4. **Reroute traffic** qua satellites khác
5. **Alert NOC** (Network Operations Center)

## 📚 Tài liệu

- **Implementation Plan**: [implementation_plan.md](file:///home/anhdoo/.gemini/antigravity/brain/1239b210-a38a-4130-810e-d0d1fac343aa/implementation_plan.md)
- **Walkthrough**: [walkthrough.md](file:///home/anhdoo/.gemini/antigravity/brain/1239b210-a38a-4130-810e-d0d1fac343aa/walkthrough.md)
- **Task List**: [task.md](file:///home/anhdoo/.gemini/antigravity/brain/1239b210-a38a-4130-810e-d0d1fac343aa/task.md)

## 🔮 Tính năng tương lai

- [ ] 3D visualization với Three.js/Cesium
- [ ] Real-time monitoring từ ns-3 simulation
- [ ] Tích hợp với Hypatia thực tế
- [ ] Machine learning cho anomaly detection
- [ ] Web dashboard với React
- [ ] Nhiều loại attack hơn (routing attacks, jamming)

## ⚠️ Lưu ý

- Đây là **demo/prototype** với mock data
- Constellation được simplified (72 vs 1584 satellites)
- Chưa tích hợp với ns-3 Hypatia simulation thực tế
- Cần root privileges nếu capture traffic thật

## 📞 Hỗ trợ

Nếu gặp vấn đề:
1. Kiểm tra virtual environment đã activate chưa
2. Đảm bảo Scapy đã cài đặt
3. Xem log chi tiết trong output

---

**Status**: ✅ Fully Functional Demo  
**Version**: 1.0  
**Last Updated**: 2026-02-02
