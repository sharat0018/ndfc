import React, { useState, useEffect, useRef } from 'react';
import { X, Send, Paperclip, Bot } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import DataService from '../../services/dataService.js';
import styles from './ChatPanel.module.css';

const ChatPanel = ({ isOpen, onClose, currentUser }) => {
    const [messages, setMessages] = useState([]);
    const [currentAgent, setCurrentAgent] = useState('MASTER_AGENT');
    const [sessionId] = useState(() => {
        const stored = localStorage.getItem('nbfc_session_id');
        if (stored) return stored;
        const newId = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
        localStorage.setItem('nbfc_session_id', newId);
        return newId;
    });
    const [conversationContext, setConversationContext] = useState(() => {
        try {
            const stored = localStorage.getItem('nbfc_conversation_context');
            return stored ? JSON.parse(stored) : {};
        } catch (error) {
            return {};
        }
    });
    const [input, setInput] = useState('');
    const [suggestions, setSuggestions] = useState([]);
    const messagesEndRef = useRef(null);
    const [isTyping, setIsTyping] = useState(false);

    useEffect(() => {
        if (currentUser && isOpen && messages.length === 0) {
            setMessages([
                { 
                    id: 1, 
                    sender: 'bot', 
                    text: `Hello ${currentUser.name}! I'm your NBFC Multi-Agent assistant. With your ${currentUser.segment?.toLowerCase()} profile and ₹${currentUser.monthly_income?.toLocaleString()} monthly income, I can help you with loans, investments, and banking services. What would you like to explore today?`,
                    agent: 'MASTER_AGENT'
                }
            ]);
            setSuggestions(['Check loan eligibility', 'View account balance', 'Investment options', 'Calculate EMI']);
        }
    }, [currentUser, isOpen]);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    const formatMessageText = (text) => {
        if (!text) return '';
        
        let formattedText = text.replace(/&amp;/g, '&');
        formattedText = formattedText.replace(/(http:\/\/localhost:\d+\/api\/v1\/[^\s]+)/g, (url) => {
            const isSanction = url.includes('generate-pdf') || url.includes('sanction');
            const label = isSanction ? '📄 DOWNLOAD SANCTION LETTER' : '📄 DOWNLOAD LOAN AGREEMENT';
            const color = isSanction ? '#28a745' : '#007bff';
            return `<a href="${url}" download style="display:inline-block;background:${color};color:white;padding:10px 20px;border-radius:6px;text-decoration:none;font-weight:bold;margin:5px 0;">${label}</a>`;
        });
        
        return formattedText.replace(/\n/g, '<br>');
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
                user_context: {
                    ...userContext,
                    conversation_context: conversationContext
                }
            };

            const apiResponse = await DataService.sendChatMessage(text, requestContext);

            if (apiResponse) {
                const botMsg = { 
                    id: Date.now() + 1, 
                    sender: 'bot', 
                    text: apiResponse.response || "I'm here to help!",
                    agent: apiResponse.agent || 'MASTER_AGENT'
                };
                setMessages(prev => [...prev, botMsg]);
                setCurrentAgent(apiResponse.agent || 'MASTER_AGENT');
                
                if (apiResponse.suggestions && Array.isArray(apiResponse.suggestions)) {
                    setSuggestions(apiResponse.suggestions);
                }
                
                if (apiResponse.context) {
                    setConversationContext(prev => {
                        const newContext = { ...prev, ...apiResponse.context };
                        localStorage.setItem('nbfc_conversation_context', JSON.stringify(newContext));
                        return newContext;
                    });
                }
            } else {
                const botMsg = { 
                    id: Date.now() + 1, 
                    sender: 'bot', 
                    text: "I'm having trouble connecting to the backend. Please refresh the page.",
                    agent: 'ERROR'
                };
                setMessages(prev => [...prev, botMsg]);
            }
        } catch (error) {
            console.error('Chat error:', error);
            const botMsg = { 
                id: Date.now() + 1, 
                sender: 'bot', 
                text: "Connection error. Please refresh the page and try again.",
                agent: 'ERROR'
            };
            setMessages(prev => [...prev, botMsg]);
        } finally {
            setIsTyping(false);
        }
    };

    return (
        <AnimatePresence>
            {isOpen && (
                <>
                    <motion.div
                        className={styles.backdrop}
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        onClick={onClose}
                    />
                    <motion.div
                        className={styles.panel}
                        initial={{ x: '100%' }}
                        animate={{ x: 0 }}
                        exit={{ x: '100%' }}
                        transition={{ type: 'spring', damping: 25, stiffness: 200 }}
                    >
                        <header className={styles.header}>
                            <div className={styles.avatar}>
                                <Bot size={24} />
                            </div>
                            <div className={styles.headerInfo}>
                                <h3>NBFC Assistant</h3>
                                <span>Online • {currentAgent.replace('_', ' ')}</span>
                            </div>
                            <button className={styles.closeBtn} onClick={onClose}>
                                <X size={20} />
                            </button>
                        </header>

                        <div className={styles.messages}>
                            {messages.map((msg) => (
                                <div key={msg.id} className={`${styles.bubble} ${msg.sender === 'user' ? styles.user : styles.bot}`}>
                                    {msg.sender === 'bot' && (
                                        <div className={styles.botInfo}>
                                            <div className={styles.botAvatar}><Bot size={14} /></div>
                                            {msg.agent && <div className={styles.agentTag}>{msg.agent.replace('_', ' ')}</div>}
                                        </div>
                                    )}
                                    <div className={styles.text} dangerouslySetInnerHTML={{__html: formatMessageText(msg.text)}}></div>
                                </div>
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
                    </motion.div>
                </>
            )}
        </AnimatePresence>
    );
};

export default ChatPanel;