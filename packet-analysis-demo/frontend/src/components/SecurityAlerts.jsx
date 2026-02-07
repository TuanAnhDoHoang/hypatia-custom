import React from 'react';
import { format } from 'date-fns';
import './SecurityAlerts.css';

function SecurityAlerts({ alerts, onClear }) {
    const getSeverityIcon = (severity) => {
        const icons = {
            'critical': '🔴',
            'high': '🟠',
            'medium': '🟡',
            'low': '🟢'
        };
        return icons[severity] || '⚪';
    };

    const formatTime = (timestamp) => {
        try {
            return format(new Date(timestamp), 'HH:mm:ss');
        } catch {
            return timestamp;
        }
    };

    const sortedAlerts = [...alerts].reverse(); // Most recent first

    return (
        <div className="security-alerts card">
            <div className="alerts-header">
                <h2>🛡️ Security Alerts</h2>
                <div className="alerts-controls">
                    <span className="alert-count">
                        {alerts.length} alert{alerts.length !== 1 ? 's' : ''}
                    </span>
                    {alerts.length > 0 && (
                        <button className="btn-clear" onClick={onClear}>
                            Clear
                        </button>
                    )}
                </div>
            </div>

            <div className="alerts-list">
                {sortedAlerts.length === 0 ? (
                    <div className="empty-state">
                        <p>No security alerts</p>
                        <p className="text-muted">System is monitoring for threats</p>
                    </div>
                ) : (
                    sortedAlerts.slice(0, 50).map((alert, idx) => (
                        <div key={idx} className={`alert-item severity-${alert.severity}`}>
                            <div className="alert-icon">
                                {getSeverityIcon(alert.severity)}
                            </div>
                            <div className="alert-content">
                                <div className="alert-title">
                                    <span className="alert-name">{alert.name || alert.description}</span>
                                    <span className={`badge badge-${alert.severity}`}>
                                        {alert.severity}
                                    </span>
                                </div>
                                <div className="alert-details">
                                    <span className="alert-time">{formatTime(alert.timestamp)}</span>
                                    {alert.source && (
                                        <span className="alert-source">
                                            From: <code>{alert.source}</code>
                                        </span>
                                    )}
                                    {alert.details?.source && (
                                        <span className="alert-source">
                                            From: <code>{alert.details.source}</code>
                                        </span>
                                    )}
                                </div>
                                {alert.description && alert.name && (
                                    <p className="alert-description">{alert.description}</p>
                                )}
                                {alert.matched_content && (
                                    <div className="alert-matched">
                                        <strong>Matched:</strong> <code>{alert.matched_content}</code>
                                    </div>
                                )}
                            </div>
                        </div>
                    ))
                )}
            </div>

            {alerts.length > 50 && (
                <div className="alerts-footer">
                    Showing 50 of {alerts.length} alerts
                </div>
            )}
        </div>
    );
}

export default SecurityAlerts;
