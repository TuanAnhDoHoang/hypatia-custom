import React, { useMemo } from 'react';
import { LineChart, Line, PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import './Statistics.css';

function Statistics({ stats, packets }) {
    // Protocol distribution
    const protocolData = useMemo(() => {
        if (!stats?.protocols) return [];

        return Object.entries(stats.protocols)
            .map(([name, value]) => ({ name, value }))
            .sort((a, b) => b.value - a.value)
            .slice(0, 6);
    }, [stats]);

    // Packet rate over time (last 100 packets)
    const packetRateData = useMemo(() => {
        if (!packets || packets.length === 0) return [];

        const recentPackets = packets.slice(-100);
        const grouped = {};

        recentPackets.forEach(packet => {
            try {
                const time = new Date(packet.timestamp);
                const second = Math.floor(time.getTime() / 1000);
                grouped[second] = (grouped[second] || 0) + 1;
            } catch (e) {
                // Skip invalid timestamps
            }
        });

        return Object.entries(grouped)
            .map(([time, count]) => ({
                time: parseInt(time),
                packets: count
            }))
            .sort((a, b) => a.time - b.time)
            .slice(-30);
    }, [packets]);

    const COLORS = [
        'var(--accent-primary)',
        'var(--accent-secondary)',
        'var(--accent-success)',
        'var(--accent-warning)',
        'var(--accent-danger)',
        '#a78bfa'
    ];

    return (
        <div className="statistics-container">
            {/* Stats Cards */}
            <div className="stats-grid">
                <div className="stat-card">
                    <div className="stat-icon">📊</div>
                    <div className="stat-content">
                        <div className="stat-value">{stats?.total_packets || 0}</div>
                        <div className="stat-label">Total Packets</div>
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon">🔒</div>
                    <div className="stat-content">
                        <div className="stat-value">{stats?.security?.total_alerts || 0}</div>
                        <div className="stat-label">Security Alerts</div>
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon">🌐</div>
                    <div className="stat-content">
                        <div className="stat-value">{stats?.security?.total_connections || 0}</div>
                        <div className="stat-label">Connections</div>
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon">⚡</div>
                    <div className="stat-content">
                        <div className="stat-value">{stats?.security?.connections_per_minute || 0}</div>
                        <div className="stat-label">Packets/Min</div>
                    </div>
                </div>
            </div>

            {/* Charts */}
            <div className="charts-grid">
                {/* Protocol Distribution */}
                <div className="chart-card card">
                    <h3>Protocol Distribution</h3>
                    {protocolData.length > 0 ? (
                        <ResponsiveContainer width="100%" height={250}>
                            <PieChart>
                                <Pie
                                    data={protocolData}
                                    cx="50%"
                                    cy="50%"
                                    labelLine={false}
                                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                                    outerRadius={80}
                                    fill="#8884d8"
                                    dataKey="value"
                                >
                                    {protocolData.map((entry, index) => (
                                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                    ))}
                                </Pie>
                                <Tooltip
                                    contentStyle={{
                                        background: 'var(--bg-card)',
                                        border: '1px solid var(--border-color)',
                                        borderRadius: '6px',
                                        color: 'var(--text-primary)'
                                    }}
                                />
                            </PieChart>
                        </ResponsiveContainer>
                    ) : (
                        <div className="chart-empty">No data yet</div>
                    )}
                </div>

                {/* Packet Rate */}
                <div className="chart-card card">
                    <h3>Packet Rate (Last 30s)</h3>
                    {packetRateData.length > 0 ? (
                        <ResponsiveContainer width="100%" height={250}>
                            <LineChart data={packetRateData}>
                                <Line
                                    type="monotone"
                                    dataKey="packets"
                                    stroke="var(--accent-primary)"
                                    strokeWidth={2}
                                    dot={false}
                                />
                                <Tooltip
                                    contentStyle={{
                                        background: 'var(--bg-card)',
                                        border: '1px solid var(--border-color)',
                                        borderRadius: '6px',
                                        color: 'var(--text-primary)'
                                    }}
                                    labelFormatter={(value) => `Time: ${value}`}
                                />
                            </LineChart>
                        </ResponsiveContainer>
                    ) : (
                        <div className="chart-empty">No data yet</div>
                    )}
                </div>
            </div>

            {/* Top Talkers */}
            {stats?.security?.top_talkers && stats.security.top_talkers.length > 0 && (
                <div className="top-talkers card">
                    <h3>🔝 Top Talkers</h3>
                    <div className="talkers-list">
                        {stats.security.top_talkers.map((talker, idx) => (
                            <div key={idx} className="talker-item">
                                <span className="talker-rank">#{idx + 1}</span>
                                <code className="talker-ip">{talker.ip}</code>
                                <span className="talker-count">{talker.packet_count} packets</span>
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}

export default Statistics;
