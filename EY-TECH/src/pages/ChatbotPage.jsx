import React, { useState, useEffect, useRef } from 'react';
import { Send, Paperclip, Bot } from 'lucide-react';
import { motion } from 'framer-motion';
import DataService from '../services/dataService.js';
import styles from './ChatbotPage.module.css';

const ChatbotPage = ({ currentUser }) => {
    const [messages, setMessages] = useState([]);
    const [sessionId] = useState(() => {
        const stored = localStorage.getItem('nbfc_chatbot_session');
        if (stored) return stored;
        const newId = `session_${Date.now()}`;
        localStorage.setItem('nbfc_chatbot_session', newId);
        return newId;
    });

    useEffect(() => {
        if (currentUser) {
            setMessages([
                { 
                    id: 1, 
                    sender: 'bot', 
                    text: `Hello ${currentUser.name}! I'm your NBFC Multi-Agent assistant. With your ${currentUser.segment?.toLowerCase()} profile and ₹${currentUser.monthly_income?.toLocaleString()} monthly income, I can help you with loans, investments, and banking services. What would you like to explore today?` 
                }
            ]);
        }
    }, [currentUser]);
    
    const [input, setInput] = useState('');
    const [suggestions, setSuggestions] = useState(['Check loan eligibility', 'View account balance', 'Investment options', 'Calculate EMI']);
    const messagesEndRef = useRef(null);
    const [isTyping, setIsTyping] = useState(false);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    const formatText = (text) => {
        if (!text) return '';
        let formatted = text.replace(/&amp;/g, '&');
        formatted = formatted.replace(/(http:\/\/localhost:\d+\/api\/v1\/[^\s]+)/g, (url) => {
            const isSanction = url.includes('generate-pdf') || url.includes('sanction');
            const label = isSanction ? '📄 DOWNLOAD SANCTION LETTER' : '📄 DOWNLOAD LOAN AGREEMENT';
            const color = isSanction ? '#28a745' : '#007bff';
            return `<a href="${url}" download style="display:inline-block;background:${color};color:white;padding:10px 20px;border-radius:6px;text-decoration:none;font-weight:bold;margin:5px 0;">${label}</a>`;
        });
        return formatted.replace(/\n/g, '<br>');
    };

    useEffect(scrollToBottom, [messages, isTyping]);

    const handleSend = async (text = input) => {
        if (!text.trim()) return;

        const userMsg = { id: Date.now(), sender: 'user', text };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setIsTyping(true);

        try {
            const userContext = {
                name: currentUser?.name,
                income: currentUser?.monthly_income,
                credit_score: currentUser?.credit_score,
                segment: currentUser?.segment,
                customer_id: currentUser?.customer_id
            };

            const requestContext = {
                session_id: sessionId,
                user_context: userContext
            };

            const apiResponse = await DataService.sendChatMessage(text, requestContext);

            if (apiResponse) {
                const botMsg = { 
                    id: Date.now() + 1, 
                    sender: 'bot', 
                    text: apiResponse.response || "I'm here to help!"
                };
                setMessages(prev => [...prev, botMsg]);
                
                if (apiResponse.suggestions && Array.isArray(apiResponse.suggestions)) {
                    setSuggestions(apiResponse.suggestions);
                }
            } else {
                const botMsg = { 
                    id: Date.now() + 1, 
                    sender: 'bot', 
                    text: "I'm having trouble connecting to the backend. Please refresh the page."
                };
                setMessages(prev => [...prev, botMsg]);
            }
        } catch (error) {
            console.error('Chat API failed:', error);
            const botMsg = { 
                id: Date.now() + 1, 
                sender: 'bot', 
                text: "Connection error. Please refresh the page and try again."
            };
            setMessages(prev => [...prev, botMsg]);
        } finally {
            setIsTyping(false);
        }
    };

    return (
        <div className={styles.container}>
            <header className={styles.header}>
                <div className={styles.avatar}>
                    <Bot size={24} />
                </div>
                <div className={styles.headerInfo}>
                    <h3>NBFC Assistant</h3>
                    <span>Online • Ready to help</span>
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
                    </motion.div>
                ))}
                {isTyping && (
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
                        <button key={idx} onClick={() => handleSend(sugg)}>{sugg}</button>
                    ))}
                </div>

                <div className={styles.inputArea}>
                    <button className={styles.attachBtn}><Paperclip size={20} /></button>
                    <input
                        type="text"
                        placeholder="Ask something..."
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyPress={(e) => e.key === 'Enter' && handleSend()}
                    />
                    <button className={styles.sendBtn} onClick={() => handleSend()}>
                        <Send size={20} />
                    </button>
                </div>
            </div>
        </div>
    );
};

export default ChatbotPage;