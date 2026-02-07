import React, { useState, useEffect } from 'react';
import api from '../services/api';
import wsService from '../services/websocket';
import PacketTable from './PacketTable';
import SecurityAlerts from './SecurityAlerts';
import Statistics from './Statistics';
import './Dashboard.css';

function Dashboard() {
    const [captureStatus, setCaptureStatus] = useState({
        running: false,
        interface: null,
        packet_count: 0
    });
    const [packets, setPackets] = useState([]);
    const [alerts, setAlerts] = useState([]);
    const [stats, setStats] = useState(null);
    const [wsConnected, setWsConnected] = useState(false);
    const [interfaces, setInterfaces] = useState([]);
    const [selectedInterface, setSelectedInterface] = useState('');
    const [filter, setFilter] = useState('');

    // Initialize
    useEffect(() => {
        // Load interfaces
        loadInterfaces();

        // Connect WebSocket
        wsService.connect();

        // WebSocket listeners
        wsService.on('connection', (data) => {
            setWsConnected(data.status === 'connected');
        });

        wsService.on('packet', (packet) => {
            setPackets(prev => [...prev.slice(-999), packet]); // Keep last 1000
        });

        wsService.on('alerts', (newAlerts) => {
            setAlerts(prev => [...prev, ...newAlerts].slice(-100)); // Keep last 100
        });

        // Poll status and stats
        const statusInterval = setInterval(loadStatus, 2000);
        const statsInterval = setInterval(loadStats, 5000);

        return () => {
            clearInterval(statusInterval);
            clearInterval(statsInterval);
            wsService.disconnect();
        };
    }, []);

    const loadInterfaces = async () => {
        try {
            const data = await api.getInterfaces();
            setInterfaces(data.interfaces);
            setSelectedInterface(data.default);
        } catch (error) {
            console.error('Error loading interfaces:', error);
        }
    };

    const loadStatus = async () => {
        try {
            const data = await api.getCaptureStatus();
            setCaptureStatus(data);
        } catch (error) {
            console.error('Error loading status:', error);
        }
    };

    const loadStats = async () => {
        try {
            const data = await api.getStatistics();
            setStats(data);
        } catch (error) {
            console.error('Error loading stats:', error);
        }
    };

    const handleStartCapture = async () => {
        try {
            await api.startCapture(selectedInterface, filter);
            loadStatus();
        } catch (error) {
            console.error('Error starting capture:', error);
            alert('Failed to start capture. Make sure backend is running with sudo.');
        }
    };

    const handleStopCapture = async () => {
        try {
            await api.stopCapture();
            loadStatus();
        } catch (error) {
            console.error('Error stopping capture:', error);
        }
    };

    const handleClearPackets = () => {
        setPackets([]);
    };

    const handleClearAlerts = () => {
        setAlerts([]);
    };

    return (
        <div className="dashboard">
            {/* Header */}
            <header className="dashboard-header">
                <div className="header-content">
                    <h1>
                        <span className="icon">🛡️</span>
                        Network Security Monitor
                    </h1>
                    <div className="header-status">
                        <span className={`status-dot ${wsConnected ? 'active' : 'inactive'}`}></span>
                        <span className="status-text">
                            {wsConnected ? 'Connected' : 'Disconnected'}
                        </span>
                    </div>
                </div>
            </header>

            {/* Control Panel */}
            <div className="control-panel card">
                <div className="control-group">
                    <label>Network Interface</label>
                    <select
                        value={selectedInterface}
                        onChange={(e) => setSelectedInterface(e.target.value)}
                        disabled={captureStatus.running}
                    >
                        {interfaces.map(iface => (
                            <option key={iface} value={iface}>{iface}</option>
                        ))}
                    </select>
                </div>

                <div className="control-group">
                    <label>BPF Filter (optional)</label>
                    <input
                        type="text"
                        placeholder="e.g., tcp port 80"
                        value={filter}
                        onChange={(e) => setFilter(e.target.value)}
                        disabled={captureStatus.running}
                    />
                </div>

                <div className="control-buttons">
                    {!captureStatus.running ? (
                        <button className="btn btn-primary" onClick={handleStartCapture}>
                            ▶ Start Capture
                        </button>
                    ) : (
                        <button className="btn btn-danger" onClick={handleStopCapture}>
                            ⏹ Stop Capture
                        </button>
                    )}

                    <button className="btn btn-secondary" onClick={handleClearPackets}>
                        🗑️ Clear Packets
                    </button>
                </div>

                {captureStatus.running && (
                    <div className="capture-info">
                        <span className="pulse" style={{ color: 'var(--accent-success)' }}>●</span>
                        Capturing on <strong>{captureStatus.interface}</strong> -
                        <strong> {captureStatus.packet_count}</strong> packets captured
                    </div>
                )}
            </div>

            {/* Main Grid */}
            <div className="dashboard-grid">
                {/* Statistics */}
                <div className="grid-item full-width">
                    <Statistics stats={stats} packets={packets} />
                </div>

                {/* Security Alerts */}
                <div className="grid-item">
                    <SecurityAlerts alerts={alerts} onClear={handleClearAlerts} />
                </div>

                {/* Packet Table */}
                <div className="grid-item wide">
                    <PacketTable packets={packets} />
                </div>
            </div>
        </div>
    );
}

export default Dashboard;
