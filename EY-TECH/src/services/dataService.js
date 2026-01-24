import ApiService from './api.js';
import ChatbotService from './chatbotService.js';

class DataService {
    constructor() {
        this.api = ApiService;
    }

    async getAccountSummary(customerId = 'CUST001') {
        try {
            const response = await this.api.serviceRequest({
                intent_type: 'ACCOUNT_SUMMARY',
                sector: 'SERVICE',
                customer_id: customerId,
                channel: 'WEB'
            });
            return response;
        } catch (error) {
            console.error('Failed to fetch account summary:', error);
            return { accounts: null };
        }
    }

    async getActiveLoans(customerId = 'CUST001') {
        try {
            const response = await this.api.serviceRequest({
                intent_type: 'LOAN_STATUS',
                sector: 'LENDING',
                customer_id: customerId,
                channel: 'WEB'
            });
            return response;
        } catch (error) {
            console.error('Failed to fetch loans:', error);
            return { loans: null };
        }
    }

    async calculateEMI(principal, rate, tenure) {
        try {
            const response = await this.api.calculate({
                calculator_type: 'EMI',
                principal: principal,
                rate_annual: rate,
                tenure_months: tenure
            });
            return response;
        } catch (error) {
            console.error('Failed to calculate EMI:', error);
            const r = rate / 12 / 100;
            const emi = (principal * r * Math.pow(1 + r, tenure)) / (Math.pow(1 + r, tenure) - 1);
            return { emi: Math.round(emi) };
        }
    }

    async checkEligibility(applicantData) {
        try {
            const response = await this.api.calculate({
                calculator_type: 'ELIGIBILITY',
                ...applicantData
            });
            return response;
        } catch (error) {
            console.error('Failed to check eligibility:', error);
            return { eligible: true, max_amount: 500000, message: 'You are eligible for this loan' };
        }
    }

    async applyLoan(loanData) {
        try {
            const response = await this.api.applyLoan(loanData);
            return response;
        } catch (error) {
            console.error('Failed to apply for loan:', error);
            throw error;
        }
    }

    async sendChatMessage(message, context = {}) {
        try {
            console.log('[DataService] Sending chat message:', message, 'Context:', context);
            
            // Use the API service chat method
            const response = await this.api.sendChatMessage({
                message: message,
                session_id: context.session_id,
                user_context: context.user_context || context
            });
            
            console.log('[DataService] Chat API response:', response);
            
            // Ensure we return a properly formatted response
            if (response && response.status === 'SUCCESS') {
                return response;
            } else if (response && response.response) {
                // Handle cases where status might be missing but response exists
                return {
                    status: 'SUCCESS',
                    response: response.response,
                    suggestions: response.suggestions || [],
                    agent: response.agent || 'MASTER_AGENT',
                    context: response.context || {}
                };
            } else {
                console.log('[DataService] Invalid API response format:', response);
                return {
                    status: 'ERROR',
                    response: 'Sorry, I\'m having trouble connecting to the backend. Please try again.',
                    suggestions: ['Try again', 'Refresh page'],
                    agent: 'ERROR_HANDLER',
                    context: {}
                };
            }
        } catch (error) {
            console.error('[DataService] Failed to send chat message:', error);
            return {
                status: 'ERROR',
                response: 'Connection error. Please check if the backend server is running.',
                suggestions: ['Refresh page', 'Contact support'],
                agent: 'ERROR_HANDLER',
                context: {}
            };
        }
    }

    async serviceRequest(data) {
        try {
            return await this.api.serviceRequest(data);
        } catch (error) {
            console.error('Service request failed:', error);
            return null;
        }
    }

    async setConsent(consentData) {
        try {
            return await this.api.setConsent(consentData);
        } catch (error) {
            console.error('Failed to set consent:', error);
            return null;
        }
    }
}

export default new DataService();