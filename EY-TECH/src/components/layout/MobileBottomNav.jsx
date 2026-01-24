import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { Home, Wallet, MessageSquare, TrendingUp, ArrowRightLeft } from 'lucide-react';
import styles from './MobileBottomNav.module.css';

const MobileBottomNav = () => {
    return (
        <nav className={styles.bottomNav}>
            <NavLink to="/" className={({ isActive }) => `${styles.navItem} ${isActive ? styles.active : ''}`}>
                <Home size={24} />
                <span>Home</span>
            </NavLink>
            <NavLink to="/loans" className={({ isActive }) => `${styles.navItem} ${isActive ? styles.active : ''}`}>
                <Wallet size={24} />
                <span>Loans</span>
            </NavLink>
            <NavLink to="/chatbot" className={({ isActive }) => `${styles.navItem} ${styles.chatbotItem} ${isActive ? styles.active : ''}`}>
                <div className={styles.iconWrapper}>
                    <MessageSquare size={24} />
                </div>
                <span>Chatbot</span>
            </NavLink>
            <NavLink to="/investments" className={({ isActive }) => `${styles.navItem} ${isActive ? styles.active : ''}`}>
                <TrendingUp size={24} />
                <span>Invest</span>
            </NavLink>
            <NavLink to="/transactions" className={({ isActive }) => `${styles.navItem} ${isActive ? styles.active : ''}`}>
                <ArrowRightLeft size={24} />
                <span>Transact</span>
            </NavLink>
        </nav>
    );
};

export default MobileBottomNav;
