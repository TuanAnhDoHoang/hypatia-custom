/**
 * API Service - Handles HTTP requests to backend
 */

import axios from 'axios';

const API_BASE_URL = '/api';

export const api = {
    // Get available network interfaces
    getInterfaces: async () => {
        const response = await axios.get(`${API_BASE_URL}/interfaces`);
        return response.data;
    },

    // Start packet capture
    startCapture: async (interface_name = null, filter = '') => {
        const response = await axios.post(`${API_BASE_URL}/capture/start`, null, {
            params: { interface: interface_name, filter_str: filter }
        });
        return response.data;
    },

    // Stop packet capture
    stopCapture: async () => {
        const response = await axios.post(`${API_BASE_URL}/capture/stop`);
        return response.data;
    },

    // Get capture status
    getCaptureStatus: async () => {
        const response = await axios.get(`${API_BASE_URL}/capture/status`);
        return response.data;
    },

    // Get packet history
    getPackets: async (limit = 100, offset = 0) => {
        const response = await axios.get(`${API_BASE_URL}/packets`, {
            params: { limit, offset }
        });
        return response.data;
    },

    // Get statistics
    getStatistics: async () => {
        const response = await axios.get(`${API_BASE_URL}/stats`);
        return response.data;
    },

    // Get security alerts
    getAlerts: async (limit = 50) => {
        const response = await axios.get(`${API_BASE_URL}/alerts`, {
            params: { limit }
        });
        return response.data;
    }
};

export default api;
