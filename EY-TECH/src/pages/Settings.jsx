import React, { useState, useEffect } from 'react';
import { usePrivacy } from '../context/PrivacyContext';
import { useTheme } from '../context/ThemeContext';
import { Shield, Bell, Moon, Sun, Globe, LogOut, ChevronRight, Lock } from 'lucide-react';
import DataService from '../services/dataService.js';
import styles from './Settings.module.css';

const Settings = ({ currentUser, onLogout }) => {
    const { showBalance, toggleBalance } = usePrivacy();
    const { theme, toggleTheme } = useTheme();
    const [notifications, setNotifications] = useState({
        email: true,
        push: true,
        sms: false
    });
    const [settings, setSettings] = useState({});

    useEffect(() => {
        const fetchSettings = async () => {
            try {
                const response = await DataService.serviceRequest({
                    intent_type: 'USER_SETTINGS',
                    sector: 'SERVICE',
                    customer_id: currentUser?.customer_id,
                        channel: 'WEB'
                });
                if (response.settings) {
                    setSettings(response.settings);
                    setNotifications(response.settings.notifications || notifications);
                }
            } catch (error) {
                console.error('Failed to fetch settings:', error);
            }
        };

        if (currentUser) {
            fetchSettings();
        }
    }, [currentUser]);

    const toggleNotif = async (key) => {
        const newNotifications = { ...notifications, [key]: !notifications[key] };
        setNotifications(newNotifications);
        
        try {
            await DataService.serviceRequest({
                intent_type: 'UPDATE_SETTINGS',
                sector: 'SERVICE',
                customer_id: currentUser?.customer_id,
                settings: { notifications: newNotifications }
            });
        } catch (error) {
            console.error('Failed to update notification settings:', error);
        }
    };

    const handleLogout = () => {
        if (window.confirm('Are you sure you want to logout?')) {
            onLogout();
        }
    };

    return (
        <div className={styles.container}>
            <header className={styles.header}>
                <h1>Settings</h1>
            </header>

            <div className={styles.section}>
                <h2>Privacy & Security</h2>
                <div className={styles.card}>
                    <div className={styles.item}>
                        <div className={styles.itemLeft}>
                            <div className={styles.iconBox}><Shield size={20} /></div>
                            <div className={styles.itemInfo}>
                                <h3>Hide Balances by Default</h3>
                                <p>Mask account balances across the app</p>
                            </div>
                        </div>
                        <label className={styles.switch}>
                            <input
                                type="checkbox"
                                checked={!showBalance}
                                onChange={toggleBalance}
                            />
                            <span className={styles.slider} />
                        </label>
                    </div>

                    <div className={styles.item}>
                        <div className={styles.itemLeft}>
                            <div className={styles.iconBox}><Lock size={20} /></div>
                            <div className={styles.itemInfo}>
                                <h3>Two-Factor Authentication</h3>
                                <p>Secure specific actions with OTP</p>
                            </div>
                        </div>
                        <label className={styles.switch}>
                            <input type="checkbox" checked readOnly />
                            <span className={styles.slider} />
                        </label>
                    </div>
                </div>
            </div>

            <div className={styles.section}>
                <h2>Notifications</h2>
                <div className={styles.card}>
                    {Object.keys(notifications).map((type) => (
                        <div key={type} className={styles.item}>
                            <div className={styles.itemLeft}>
                                <div className={styles.iconBox}><Bell size={20} /></div>
                                <div className={styles.itemInfo}>
                                    <h3 style={{ textTransform: 'capitalize' }}>{type} Notifications</h3>
                                    <p>Receive updates via {type}</p>
                                </div>
                            </div>
                            <label className={styles.switch}>
                                <input
                                    type="checkbox"
                                    checked={notifications[type]}
                                    onChange={() => toggleNotif(type)}
                                />
                                <span className={styles.slider} />
                            </label>
                        </div>
                    ))}
                </div>
            </div>

            <div className={styles.section}>
                <h2>Preferences</h2>
                <div className={styles.card}>
                    <div className={styles.item}>
                        <div className={styles.itemLeft}>
                            <div className={styles.iconBox}>
                                {theme === 'dark' ? <Moon size={20} /> : <Sun size={20} />}
                            </div>
                            <div className={styles.itemInfo}>
                                <h3>App Theme</h3>
                                <p>{theme === 'dark' ? 'Dark Mode' : 'Light Mode'}</p>
                            </div>
                        </div>
                        <label className={styles.switch}>
                            <input
                                type="checkbox"
                                checked={theme === 'dark'}
                                onChange={toggleTheme}
                            />
                            <span className={styles.slider} />
                        </label>
                    </div>
                    <div className={`${styles.item} ${styles.linkItem}`}>
                        <div className={styles.itemLeft}>
                            <div className={styles.iconBox}><Globe size={20} /></div>
                            <span>Language (English)</span>
                        </div>
                        <ChevronRight size={18} className={styles.chevron} />
                    </div>
                </div>
            </div>

            <div className={styles.section}>
                <button className={styles.logoutBtn} onClick={handleLogout}>
                    <LogOut size={20} /> Logout
                </button>
            </div>
        </div>
    );
};

export default Settings;
