import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '../context/CustomerAuth';
import { Send, Paperclip, Bot } from 'lucide-react';
import { motion } from 'framer-motion';
import styles from './ChatbotPage.module.css';

const InvestmentChatPage = () => {
  const { currentUser: customer, logout } = useAuth();
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [userType, setUserType] = useState('general');
  const [sessionId] = useState(() => {
    const stored = localStorage.getItem('investment_chat_session');
    if (stored) return stored;
    const newId = `inv_session_${Date.now()}`;
    localStorage.setItem('investment_chat_session', newId);
    return newId;
  });
  const messagesEndRef = useRef(null);
  const [suggestions, setSuggestions] = useState([
    'Show me trending stocks today',
    'Best mutual funds for SIP',
    'Market sentiment analysis',
    'Gold price today'
  ]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  // Load messages from localStorage on component mount
  useEffect(() => {
    const savedMessages = localStorage.getItem(`investment_messages_${sessionId}`);
    if (savedMessages) {
      setMessages(JSON.parse(savedMessages));
    }
  }, [sessionId]);

  // Save messages to localStorage whenever messages change
  useEffect(() => {
    if (messages.length > 0) {
      localStorage.setItem(`investment_messages_${sessionId}`, JSON.stringify(messages));
    }
  }, [messages, sessionId]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    const savedMessages = localStorage.getItem(`investment_messages_${sessionId}`);
    if (savedMessages && savedMessages !== '[]') {
      setMessages(JSON.parse(savedMessages));
    } else if (customer) {
      const welcomeMsg = [
        { 
          id: 1, 
          sender: 'bot', 
          text: `Hello ${customer.name}! I'm your Investment Assistant powered by Ollama llama3.2:1b. With your ₹${customer.monthly_income?.toLocaleString()} monthly income, I can help you with Indian stock market analysis, SIP recommendations, and investment planning. What would you like to explore today?` 
        }
      ];
      setMessages(welcomeMsg);
      setSuggestions([]);
    }
  }, [customer, sessionId]);

  const sendMessage = async (text = inputMessage) => {
    if (!text.trim() || isLoading) return;

    const userMessage = text.trim();
    setInputMessage('');
    setIsLoading(true);

    // Add user message
    const userMsg = { id: Date.now(), sender: 'user', text: userMessage };
    setMessages(prev => [...prev, userMsg]);

    try {
      const conversationHistory = messages.map(msg => 
        `${msg.sender === 'user' ? 'User' : 'Assistant'}: ${msg.text}`
      ).join('\n');
      
      const contextPrompt = conversationHistory ? 
        `Conversation History:\n${conversationHistory}\n\nUser: ${userMessage}\n\nAssistant:` : 
        `User: ${userMessage}\n\nAssistant:`;

      const response = await fetch('/api/v1/investment/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: contextPrompt,
          user_type: userType,
          model: 'ollama',
          session_id: sessionId,
          customer_context: {
            name: customer?.name,
            income: customer?.monthly_income,
            segment: customer?.segment
          }
        }),
      });

      const data = await response.json();

      // Add AI response
      const botMsg = {
        id: Date.now() + 1,
        sender: 'bot',
        text: data.response || 'Sorry, I could not process your request.',
        modelUsed: data.model_used,
        hasStockData: data.has_stock_data
      };
      setMessages(prev => [...prev, botMsg]);

      // Update suggestions based on context
      if (data.has_stock_data) {
        setSuggestions([]);
      }

    } catch (error) {
      console.error('Error:', error);
      const errorMsg = {
        id: Date.now() + 1,
        sender: 'bot',
        text: 'Sorry, there was an error connecting to the investment service. Please ensure Ollama is running with llama3.2:1b model.'
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const formatText = (text) => {
    if (!text) return '';
    return text.replace(/\n/g, '<br>');
  };

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        <div className={styles.avatar}>
          <Bot size={24} />
        </div>
        <div className={styles.headerInfo}>
          <h3>Investment Assistant (Ollama llama3.2:1b)</h3>
          <span>Online • {customer?.name} • ₹{customer?.monthly_income?.toLocaleString()}/month</span>
        </div>
        <div className={styles.headerControls}>
          <button onClick={() => {
            localStorage.removeItem(`investment_messages_${sessionId}`);
            localStorage.removeItem('investment_chat_session');
            window.location.reload();
          }} className={styles.smallBtn}>
            New Chat
          </button>
          <button onClick={logout} className={styles.smallBtn}>
            Logout
          </button>
        </div>
      </header>

      <div className={styles.messages}>
        {messages.map((msg) => (
          <motion.div
            key={msg.id}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className={`${styles.bubble} ${msg.sender === 'user' ? styles.user : styles.bot}`}
          >
            {msg.sender === 'bot' && <div className={styles.botAvatar}><Bot size={14} /></div>}
            <div className={styles.text} dangerouslySetInnerHTML={{__html: formatText(msg.text)}}></div>
            {msg.sender === 'bot' && msg.modelUsed && (
              <div className={styles.messageInfo}>
                {msg.hasStockData && <span className={styles.stockBadge}>📊 Live Data</span>}
                <span className={styles.modelBadge}>{msg.modelUsed}</span>
              </div>
            )}
          </motion.div>
        ))}
        {isLoading && (
          <div className={`${styles.bubble} ${styles.bot}`}>
            <div className={styles.botAvatar}><Bot size={14} /></div>
            <div className={styles.typingIndicator}>
              <span></span><span></span><span></span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className={styles.footer}>
        <div className={styles.suggestions}>
          {suggestions.map((sugg, idx) => (
            <button key={idx} onClick={() => sendMessage(sugg)}>{sugg}</button>
          ))}
        </div>

        <div className={styles.inputArea}>
          <button className={styles.attachBtn}><Paperclip size={20} /></button>
          <input
            type="text"
            placeholder="Ask about Indian stocks, NSE/BSE, SIPs, mutual funds..."
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            disabled={isLoading}
          />
          <button 
            className={styles.sendBtn} 
            onClick={() => sendMessage()}
            disabled={isLoading || !inputMessage.trim()}
          >
            <Send size={20} />
          </button>
        </div>
      </div>
    </div>
  );
};

export default InvestmentChatPage;