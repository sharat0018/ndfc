import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Link } from 'react-router-dom';
import { Bell, Calendar, Gift, CheckCheck, Trash2, ArrowLeft } from 'lucide-react';
import DataService from '../services/dataService.js';
import styles from './Notifications.module.css';

const Notifications = ({ currentUser }) => {
    const [activeTab, setActiveTab] = useState('alerts');
    const [notifications, setNotifications] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchNotifications = async () => {
            try {
                const response = await DataService.serviceRequest({
                    intent_type: 'NOTIFICATIONS',
                    sector: 'SERVICE',
                    customer_id: currentUser?.customer_id,
                        channel: 'WEB'
                });
                if (response.notifications) {
                    setNotifications(response.notifications);
                } else {
                    // User-specific notifications
                    const userNotifs = [
                        { id: 1, type: 'alert', title: 'Credit Score Update', message: `Your credit score is ${currentUser?.credit_score}. Keep it up!`, time: '2 hours ago', read: false },
                        { id: 2, type: 'reminder', title: 'Loan Eligibility', message: `You're eligible for loans up to ₹${(currentUser?.monthly_income * 10)?.toLocaleString()}`, time: 'Yesterday', read: true },
                        { id: 3, type: 'offer', title: 'Special Rate Offer', message: `Get ${currentUser?.credit_score > 750 ? '0.5%' : '0.25%'} discount on home loans`, time: '1 day ago', read: false },
                        { id: 4, type: 'alert', title: 'Profile Verification', message: `Welcome ${currentUser?.name}! Your profile is verified.`, time: '3 days ago', read: true },
                        { id: 5, type: 'reminder', title: 'Monthly Income Update', message: `Current monthly income: ₹${currentUser?.monthly_income?.toLocaleString()}`, time: '4 hours ago', read: false },
                    ];
                    setNotifications(userNotifs);
                }
            } catch (error) {
                console.error('Failed to fetch notifications:', error);
                setNotifications([
                    { id: 1, type: 'alert', title: 'Welcome!', message: 'Welcome to NBFC Multi-Agent System', time: '1 hour ago', read: false }
                ]);
            } finally {
                setLoading(false);
            }
        };

        if (currentUser) {
            fetchNotifications();
        }
    }, [currentUser]);

    if (loading) {
        return <div className={styles.container}>Loading notifications...</div>;
    }

    const tabs = [
        { id: 'alerts', label: 'Alerts', icon: Bell },
        { id: 'reminders', label: 'Reminders', icon: Calendar },
        { id: 'offers', label: 'Offers', icon: Gift },
    ];

    const filteredNotifs = notifications.filter(n => n.type === activeTab);

    const markAllRead = () => {
        setNotifications(notifications.map(n => n.type === activeTab ? { ...n, read: true } : n));
    };

    const clearAll = () => {
        setNotifications(notifications.filter(n => n.type !== activeTab));
    };

    return (
        <div className={styles.container}>
            <header className={styles.header}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                    <Link to="/" style={{ color: 'var(--color-text-main)', display: 'flex', alignItems: 'center' }}>
                        <ArrowLeft size={24} />
                    </Link>
                    <h1>Notifications</h1>
                </div>
                <div className={styles.controls}>
                    <button className={styles.controlBtn} onClick={markAllRead}>
                        <CheckCheck size={16} /> Mark all read
                    </button>
                    <button className={styles.controlBtn} onClick={clearAll} style={{ color: '#ef4444' }}>
                        <Trash2 size={16} /> Clear all
                    </button>
                </div>
            </header>

            <div className={styles.tabsContainer}>
                {tabs.map(tab => (
                    <button
                        key={tab.id}
                        className={`${styles.tab} ${activeTab === tab.id ? styles.activeTab : ''}`}
                        onClick={() => setActiveTab(tab.id)}
                    >
                        <tab.icon size={18} />
                        {tab.label}
                    </button>
                ))}
            </div>

            <div className={styles.list}>
                <AnimatePresence mode="popLayout">
                    {filteredNotifs.length > 0 ? (
                        filteredNotifs.map((notif) => (
                            <motion.div
                                key={notif.id}
                                layout
                                initial={{ opacity: 0, x: -20 }}
                                animate={{ opacity: 1, x: 0 }}
                                exit={{ opacity: 0, scale: 0.95 }}
                                className={`${styles.item} ${!notif.read ? styles.unread : ''}`}
                            >
                                <div className={styles.iconBox}>
                                    {activeTab === 'alerts' && <Bell size={20} />}
                                    {activeTab === 'reminders' && <Calendar size={20} />}
                                    {activeTab === 'offers' && <Gift size={20} />}
                                </div>
                                <div className={styles.content}>
                                    <div className={styles.row}>
                                        <h3 className={styles.title}>{notif.title}</h3>
                                        <span className={styles.time}>{notif.time}</span>
                                    </div>
                                    <p className={styles.message}>{notif.message}</p>
                                </div>
                                {!notif.read && <div className={styles.dot} />}
                            </motion.div>
                        ))
                    ) : (
                        <motion.div
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            className={styles.emptyState}
                        >
                            <Bell size={48} style={{ opacity: 0.2 }} />
                            <p>No new notifications</p>
                        </motion.div>
                    )}
                </AnimatePresence>
            </div>
        </div>
    );
};

export default Notifications;
