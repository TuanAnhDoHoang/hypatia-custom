import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './index.css';

function Dashboard() {
    const [topology, setTopology] = useState(null);
    const [summary, setSummary] = useState(null);
    const [currentTime, setCurrentTime] = useState(0);
    const [networkState, setNetworkState] = useState(null);
    const [isPlaying, setIsPlaying] = useState(false);
    const [loading, setLoading] = useState(true);

    // Load initial data
    useEffect(() => {
        const loadData = async () => {
            try {
                const [topoRes, summaryRes] = await Promise.all([
                    axios.get('/api/topology'),
                    axios.get('/api/summary')
                ]);

                setTopology(topoRes.data);
                setSummary(summaryRes.data);
                setLoading(false);
            } catch (error) {
                console.error('Error loading data:', error);
                setLoading(false);
            }
        };

        loadData();
    }, []);

    // Load network state when time changes
    useEffect(() => {
        if (!topology) return;

        const loadState = async () => {
            try {
                const res = await axios.get(`/api/state/${currentTime}`);
                setNetworkState(res.data);
            } catch (error) {
                console.error('Error loading state:', error);
            }
        };

        loadState();
    }, [currentTime, topology]);

    // Auto-play functionality
    useEffect(() => {
        if (!isPlaying || !topology) return;

        const interval = setInterval(() => {
            setCurrentTime(t => {
                if (t >= topology.duration) {
                    setIsPlaying(false);
                    return 0;
                }
                return t + 1;
            });
        }, 1000);

        return () => clearInterval(interval);
    }, [isPlaying, topology]);

    if (loading) {
        return (
            <div className="loading">
                <div className="spinner"></div>
                <span>Loading Starlink Network...</span>
            </div>
        );
    }

    return (
        <div className="dashboard">
            {/* Header */}
            <div className="dashboard-header">
                <div className="dashboard-title">
                    <span>🛰️ Starlink NOC Dashboard</span>
                    <div className="status-indicator"></div>
                </div>
                <div className="header-stats">
                    {summary && (
                        <>
                            <span>Duration: {summary.duration}s</span>
                            <span style={{ marginLeft: '2rem' }}>
                                {summary.attack_detected ? '🔴 Attack Detected' : '✅ No Attacks'}
                            </span>
                        </>
                    )}
                </div>
            </div>

            {/* Main Content */}
            <div className="dashboard-main">
                {/* Timeline Controller */}
                <TimelineController
                    currentTime={currentTime}
                    maxTime={topology?.duration || 0}
                    isPlaying={isPlaying}
                    onTimeChange={setCurrentTime}
                    onPlayPause={() => setIsPlaying(!isPlaying)}
                    attackWindow={summary?.attack_window}
                />

                {/* Network Status */}
                <NetworkStatus
                    groundStations={topology?.ground_stations || []}
                    networkState={networkState}
                />

                {/* Attack Panel */}
                <AttackPanel
                    alerts={networkState?.alerts || []}
                    summary={summary}
                    currentTime={currentTime}
                />
            </div>
        </div>
    );
}

function TimelineController({ currentTime, maxTime, isPlaying, onTimeChange, onPlayPause, attackWindow }) {
    const progress = maxTime > 0 ? (currentTime / maxTime) * 100 : 0;

    const formatTime = (seconds) => {
        const mins = Math.floor(seconds / 60);
        const secs = seconds % 60;
        return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    };

    return (
        <div className="timeline-controller card">
            <div className="card-header">Timeline Control</div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                <div className="timeline-controls">
                    <button onClick={onPlayPause}>
                        {isPlaying ? '⏸️ Pause' : '▶️ Play'}
                    </button>
                    <button onClick={() => onTimeChange(0)}>⏮️ Reset</button>
                </div>

                <div className="timeline-slider">
                    <div className="timeline-progress" style={{ width: `${progress}%` }}></div>
                    <input
                        type="range"
                        min="0"
                        max={maxTime}
                        value={currentTime}
                        onChange={(e) => onTimeChange(parseInt(e.target.value))}
                    />

                    {/* Attack window marker */}
                    {attackWindow && (
                        <div
                            style={{
                                position: 'absolute',
                                left: `${(attackWindow.start / maxTime) * 100}%`,
                                width: `${((attackWindow.end - attackWindow.start) / maxTime) * 100}%`,
                                height: '100%',
                                background: 'rgba(255, 51, 102, 0.3)',
                                pointerEvents: 'none',
                                borderRadius: '4px'
                            }}
                        />
                    )}
                </div>

                <div className="time-display">
                    {formatTime(currentTime)} / {formatTime(maxTime)}
                </div>
            </div>
        </div>
    );
}

function NetworkStatus({ groundStations, networkState }) {
    const getNodeStatus = (ip) => {
        if (!networkState?.nodes?.[ip]) return 'healthy';
        return networkState.nodes[ip].status;
    };

    const getNodeStats = (ip) => {
        if (!networkState?.nodes?.[ip]) {
            return { incoming: 0, outgoing: 0, total: 0 };
        }
        return networkState.nodes[ip];
    };

    return (
        <div className="network-status card">
            <div className="card-header">Ground Stations Status</div>

            <div className="nodes-grid">
                {groundStations.map(gs => {
                    const status = getNodeStatus(gs.ip);
                    const stats = getNodeStats(gs.ip);

                    return (
                        <div key={gs.id} className={`node-card ${status === 'under_attack' ? 'under-attack' : ''}`}>
                            <div className="node-header">
                                <div className="node-name">{gs.name}</div>
                                <div className={`node-status-badge ${status === 'under_attack' ? 'attack' : status === 'high_traffic' ? 'warning' : ''}`}></div>
                            </div>

                            <div className="node-ip">{gs.ip}</div>

                            <div className="node-stats">
                                <div className="stat">
                                    <span className="stat-label">IN</span>
                                    <span className="stat-value">{stats.incoming}</span>
                                </div>
                                <div className="stat">
                                    <span className="stat-label">OUT</span>
                                    <span className="stat-value">{stats.outgoing}</span>
                                </div>
                                <div className="stat">
                                    <span className="stat-label">TOTAL</span>
                                    <span className="stat-value">{stats.total}</span>
                                </div>
                            </div>

                            {status === 'under_attack' && (
                                <div style={{ marginTop: '0.5rem', color: 'var(--accent-red)', fontSize: '0.8rem', fontWeight: '600' }}>
                                    ⚠️ UNDER ATTACK
                                </div>
                            )}
                        </div>
                    );
                })}
            </div>

            {networkState && (
                <div style={{ marginTop: '1.5rem', padding: '1rem', background: 'var(--bg-hover)', borderRadius: '6px' }}>
                    <div style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
                        Network Activity: <strong style={{ color: 'var(--accent-cyan)' }}>{networkState.total_packets}</strong> packets/sec
                        {' • '}
                        Active Links: <strong style={{ color: 'var(--accent-cyan)' }}>{networkState.links?.length || 0}</strong>
                    </div>
                </div>
            )}
        </div>
    );
}

function AttackPanel({ alerts, summary, currentTime }) {
    const isInAttackWindow = summary?.attack_window &&
        currentTime >= summary.attack_window.start &&
        currentTime <= summary.attack_window.end;

    return (
        <div className="attack-panel card">
            <div className="card-header">Security Alerts</div>

            {alerts.length === 0 && !isInAttackWindow ? (
                <div className="no-attacks">
                    ✅ No active threats detected
                </div>
            ) : (
                <>
                    {alerts.map((alert, idx) => (
                        <div key={idx} className="alert-card">
                            <div className="alert-header">
                                <span className="alert-type">{alert.alert_type.replace('_', ' ')}</span>
                                <span className={`alert-severity ${alert.severity.toLowerCase()}`}>
                                    {alert.severity}
                                </span>
                            </div>

                            <div className="alert-details">
                                <div><strong>Target:</strong> {alert.target}</div>
                                <div><strong>Attackers:</strong> {alert.attacker_count} sources</div>
                                <div>{alert.description}</div>
                            </div>
                        </div>
                    ))}

                    {summary?.attack_detected && isInAttackWindow && (
                        <div style={{ marginTop: '1rem', padding: '1rem', background: 'rgba(255, 51, 102, 0.1)', borderRadius: '6px', border: '1px solid var(--accent-red)' }}>
                            <div style={{ fontWeight: '600', marginBottom: '0.5rem', color: 'var(--accent-red)' }}>
                                🎯 DDoS Attack in Progress
                            </div>
                            <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                                <div><strong>Target:</strong> {summary.main_target}</div>
                                <div><strong>Attackers:</strong> {summary.attackers?.join(', ')}</div>
                                <div><strong>Duration:</strong> {summary.attack_window.start}s - {summary.attack_window.end}s</div>
                            </div>
                        </div>
                    )}
                </>
            )}
        </div>
    );
}

export default Dashboard;
