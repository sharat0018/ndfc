// DISABLED - API ONLY MODE
class ChatbotService {
    async processMessage(message, context) {
        throw new Error('Local chatbot service disabled - use API only');
    }
}

export default new ChatbotService();