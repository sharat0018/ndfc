const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const API_VERSION = import.meta.env.VITE_API_VERSION || 'v1';

class ApiService {
    constructor() {
        this.baseURL = `${API_BASE_URL}/api/${API_VERSION}`;
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers,
            },
            ...options,
        };

        if (config.body && typeof config.body === 'object') {
            config.body = JSON.stringify(config.body);
        }

        try {
            console.log(`[API] Making request to: ${url}`);
            console.log(`[API] Request config:`, config);
            
            const response = await fetch(url, config);
            
            console.log(`[API] Response status: ${response.status}`);
            
            if (!response.ok) {
                const errorText = await response.text();
                console.error(`[API] HTTP error! status: ${response.status}, body: ${errorText}`);
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const jsonResponse = await response.json();
            console.log(`[API] SUCCESS response:`, jsonResponse);
            return jsonResponse;
        } catch (error) {
            console.error('[API] Request failed:', error);
            
            // Try alternative ports if main port fails
            if (error.message.includes('Failed to fetch') || error.message.includes('fetch') || error.name === 'TypeError') {
                console.log('[API] Trying alternative ports...');
                const altPorts = [8000, 8001, 8002, 8003];
                const currentPort = new URL(this.baseURL).port || '8000';
                
                for (const port of altPorts) {
                    if (port.toString() !== currentPort) {
                        try {
                            const altUrl = `http://localhost:${port}/api/${API_VERSION}${endpoint}`;
                            console.log(`[API] Trying port ${port}:`, altUrl);
                            const altResponse = await fetch(altUrl, config);
                            if (altResponse.ok) {
                                console.log(`[API] SUCCESS Found working port: ${port}`);
                                this.baseURL = `http://localhost:${port}/api/${API_VERSION}`;
                                const altJsonResponse = await altResponse.json();
                                console.log(`[API] Alternative port response:`, altJsonResponse);
                                return altJsonResponse;
                            }
                        } catch (altError) {
                            console.log(`[API] Port ${port} failed:`, altError.message);
                            continue;
                        }
                    }
                }
                console.log('[API] All ports failed');
            }
            throw error;
        }
    }

    // Loan Application
    async applyLoan(loanData) {
        return this.request('/loan/apply', {
            method: 'POST',
            body: loanData,
        });
    }

    // Calculator
    async calculate(calculatorData) {
        return this.request('/calculator', {
            method: 'POST',
            body: calculatorData,
        });
    }

    // Service Requests
    async serviceRequest(serviceData) {
        return this.request('/service', {
            method: 'POST',
            body: serviceData,
        });
    }

    // Consent Management
    async setConsent(consentData) {
        return this.request('/consent', {
            method: 'POST',
            body: consentData,
        });
    }

    async getConsent(sessionId, customerId) {
        return this.request(`/consent/${sessionId}/${customerId}`);
    }

    // Document Upload
    async uploadDocument(documentData) {
        return this.request('/document/upload', {
            method: 'POST',
            body: documentData,
        });
    }

    // DSA Handover
    async dsaHandover(handoverData) {
        return this.request('/dsa/handover', {
            method: 'POST',
            body: handoverData,
        });
    }

    // Chat
    async sendChatMessage(chatData) {
        return this.request('/chat', {
            method: 'POST',
            body: chatData,
        });
    }

    // Health Check
    async healthCheck() {
        return this.request('/health');
    }
}

export default new ApiService();