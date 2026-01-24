import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { MessageSquareText, BarChart3 } from 'lucide-react';
import styles from './FloatingChatbotButton.module.css';

const FloatingChatbotButton = ({ currentUser }) => {
    const navigate = useNavigate();
    const location = useLocation();
    
    // Show DHAN AI button on investments page, regular chatbot elsewhere
    const isInvestmentsPage = location.pathname === '/investments';
    
    const handleClick = () => {
        if (isInvestmentsPage) {
            navigate('/investment-chat');
        } else {
            navigate('/chatbot');
        }
    };
    
    return (
        <button className={styles.chatbotBtn} onClick={handleClick} aria-label="Open Chatbot">
            {isInvestmentsPage ? <BarChart3 size={28} /> : <MessageSquareText size={28} />}
            <span className={styles.tooltip}>
                {isInvestmentsPage ? 'DHAN AI Investment Assistant' : 'Chat with NBFC Assistant'}
            </span>
        </button>
    );
};

export default FloatingChatbotButton;
