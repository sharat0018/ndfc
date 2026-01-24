import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Zap, Send, FileText, TrendingUp } from 'lucide-react';
import DataService from '../../services/dataService.js';
import styles from './QuickActions.module.css';

const QuickActions = ({ currentUser }) => {
    const navigate = useNavigate();

    const handleAction = async (actionType) => {
        switch (actionType) {
            case 'Transfer':
                try {
                    await DataService.serviceRequest({
                        intent_type: 'FUND_TRANSFER',
                        sector: 'SERVICE',
                        customer_id: currentUser?.customer_id,
                        channel: 'WEB'
                    });
                    alert('Transfer feature - Coming soon!');
                } catch (error) {
                    alert('Transfer feature - Coming soon!');
                }
                break;
            case 'Pay Bills':
                try {
                    await DataService.serviceRequest({
                        intent_type: 'BILL_PAYMENT',
                        sector: 'SERVICE',
                        customer_id: currentUser?.customer_id,
                        channel: 'WEB'
                    });
                    alert('Bill payment feature - Coming soon!');
                } catch (error) {
                    alert('Bill payment feature - Coming soon!');
                }
                break;
            case 'Apply Loan':
                navigate('/loans');
                break;
            case 'Invest':
                navigate('/investments');
                break;
            default:
                break;
        }
    };

    const actions = [
        { icon: Send, label: 'Transfer', color: '#6366f1' },
        { icon: Zap, label: 'Pay Bills', color: '#f59e0b' },
        { icon: FileText, label: 'Apply Loan', color: '#ec4899' },
        { icon: TrendingUp, label: 'Invest', color: '#10b981' },
    ];

    return (
        <div className={styles.container}>
            {actions.map((action, index) => (
                <button 
                    key={index} 
                    className={styles.btn}
                    onClick={() => handleAction(action.label)}
                >
                    <div className={styles.iconBox} style={{ backgroundColor: `${action.color}15`, color: action.color }}>
                        <action.icon size={24} />
                    </div>
                    <span className={styles.label}>{action.label}</span>
                </button>
            ))}
        </div>
    );
};

export default QuickActions;
