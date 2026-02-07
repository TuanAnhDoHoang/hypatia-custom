import React, { useState } from 'react';
import { format } from 'date-fns';
import './PacketTable.css';

function PacketTable({ packets }) {
    const [selectedPacket, setSelectedPacket] = useState(null);
    const [filter, setFilter] = useState('');

    const getProtocolColor = (protocol) => {
        const colors = {
            'TCP': 'var(--accent-primary)',
            'UDP': 'var(--accent-secondary)',
            'ICMP': 'var(--accent-warning)',
            'ARP': 'var(--accent-success)',
            'DNS': '#a78bfa',
            'HTTP': '#f472b6'
        };
        return colors[protocol] || 'var(--text-secondary)';
    };

    const getPacketInfo = (packet) => {
        let src = '-';
        let dst = '-';
        let protocol = packet.layers?.[packet.layers.length - 1] || 'Unknown';
        let port = '-';

        if (packet.ip) {
            src = packet.ip.src;
            dst = packet.ip.dst;
        }

        if (packet.tcp) {
            protocol = 'TCP';
            port = packet.tcp.dport;
        } else if (packet.udp) {
            protocol = 'UDP';
            port = packet.udp.dport;
        } else if (packet.icmp) {
            protocol = 'ICMP';
        } else if (packet.arp) {
            protocol = 'ARP';
            src = packet.arp.psrc;
            dst = packet.arp.pdst;
        }

        return { src, dst, protocol, port };
    };

    const filteredPackets = packets.filter(packet => {
        if (!filter) return true;
        const info = getPacketInfo(packet);
        const searchStr = `${info.src} ${info.dst} ${info.protocol} ${packet.summary}`.toLowerCase();
        return searchStr.includes(filter.toLowerCase());
    });

    const formatTime = (timestamp) => {
        try {
            return format(new Date(timestamp), 'HH:mm:ss.SSS');
        } catch {
            return timestamp;
        }
    };

    return (
        <div className="packet-table-container card">
            <div className="table-header">
                <h2>📦 Live Packets</h2>
                <div className="table-controls">
                    <input
                        type="text"
                        placeholder="Filter packets..."
                        value={filter}
                        onChange={(e) => setFilter(e.target.value)}
                        className="filter-input"
                    />
                    <span className="packet-count">{filteredPackets.length} packets</span>
                </div>
            </div>

            <div className="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Time</th>
                            <th>Source</th>
                            <th>Destination</th>
                            <th>Protocol</th>
                            <th>Length</th>
                            <th>Info</th>
                        </tr>
                    </thead>
                    <tbody>
                        {filteredPackets.slice(-100).reverse().map((packet, idx) => {
                            const info = getPacketInfo(packet);
                            const hasAlerts = packet.alerts && packet.alerts.length > 0;

                            return (
                                <tr
                                    key={idx}
                                    onClick={() => setSelectedPacket(packet)}
                                    className={hasAlerts ? 'has-alert' : ''}
                                >
                                    <td className="time-cell">{formatTime(packet.timestamp)}</td>
                                    <td className="mono">{info.src}</td>
                                    <td className="mono">{info.dst}</td>
                                    <td>
                                        <span
                                            className="protocol-badge"
                                            style={{ color: getProtocolColor(info.protocol) }}
                                        >
                                            {info.protocol}
                                        </span>
                                    </td>
                                    <td>{packet.length} bytes</td>
                                    <td className="info-cell">
                                        {hasAlerts && <span className="alert-indicator">⚠️</span>}
                                        {packet.summary}
                                    </td>
                                </tr>
                            );
                        })}
                    </tbody>
                </table>

                {filteredPackets.length === 0 && (
                    <div className="empty-state">
                        <p>No packets captured yet</p>
                        <p className="text-muted">Start capture to see packets here</p>
                    </div>
                )}
            </div>

            {/* Packet Details Modal */}
            {selectedPacket && (
                <div className="modal-overlay" onClick={() => setSelectedPacket(null)}>
                    <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                        <div className="modal-header">
                            <h3>Packet Details</h3>
                            <button onClick={() => setSelectedPacket(null)}>✕</button>
                        </div>
                        <div className="modal-body">
                            <pre>{JSON.stringify(selectedPacket, null, 2)}</pre>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}

export default PacketTable;
