import React, { useState } from 'react';
import { NavLink } from 'react-router-dom';
import {
    LayoutDashboard,
    Wallet,
    TrendingUp,
    Bell,
    ArrowRightLeft,
    User,
    Settings,
    MessageSquare,
    ChevronLeft,
    ChevronRight,
    LogOut,
    Sun,
    Moon,
    BarChart3
} from 'lucide-react';
import styles from './Sidebar.module.css';

import { useTheme } from '../../context/ThemeContext';

const Sidebar = ({ isOpen, onClose }) => {
    const [collapsed, setCollapsed] = useState(false);
    const { theme, toggleTheme } = useTheme();

    const menuItems = [
        { icon: LayoutDashboard, label: 'Dashboard', path: '/' },
        { icon: Wallet, label: 'Loans', path: '/loans' },
        { icon: TrendingUp, label: 'Investments', path: '/investments' },
        { icon: ArrowRightLeft, label: 'Transactions', path: '/transactions' },
        { icon: User, label: 'Profile', path: '/profile' },
        { icon: MessageSquare, label: 'Loan Assistant', path: '/chatbot' },
        { icon: BarChart3, label: 'Investment Chat', path: '/investment-chat' },
        { icon: Settings, label: 'Settings', path: '/settings' },
    ];

    const handleToggle = () => setCollapsed(!collapsed);

    return (
        <>
            {/* Mobile Overlay */}
            <div
                className={`${styles.overlay} ${isOpen ? styles.showOverlay : ''}`}
                onClick={onClose}
            />

            <aside className={`${styles.sidebar} ${collapsed ? styles.collapsed : ''} ${isOpen ? styles.mobileOpen : ''}`}>
                {/* ... header ... */}
                <div className={styles.header}>
                    <div className={styles.logo}>
                        <div className={styles.logoIcon} />
                        {!collapsed && <span className={styles.logoText}>NeoBank</span>}
                    </div>
                    <button className={styles.toggleBtn} onClick={handleToggle}>
                        {collapsed ? <ChevronRight size={20} /> : <ChevronLeft size={20} />}
                    </button>
                </div>

                <nav className={styles.nav}>
                    {menuItems.map((item) => (
                        <NavLink
                            key={item.path}
                            to={item.path}
                            onClick={() => onClose()} // Close sidebar on mobile nav
                            className={({ isActive }) =>
                                `${styles.navItem} ${isActive ? styles.active : ''}`
                            }
                        >
                            {({ isActive }) => (
                                <>
                                    <item.icon size={20} className={styles.icon} />
                                    {!collapsed && <span className={styles.label}>{item.label}</span>}
                                    {isActive && !collapsed && <div className={styles.activeIndicator} />}
                                </>
                            )}
                        </NavLink>
                    ))}
                </nav>

                <div className={styles.footer}>
                    <button className={styles.navItem} onClick={toggleTheme}>
                        {theme === 'dark' ? <Moon size={20} className={styles.icon} /> : <Sun size={20} className={styles.icon} />}
                        {!collapsed && <span className={styles.label}>{theme === 'dark' ? 'Dark Mode' : 'Light Mode'}</span>}
                    </button>
                    <button className={styles.navItem}>
                        <LogOut size={20} className={styles.icon} />
                        {!collapsed && <span className={styles.label}>Logout</span>}
                    </button>
                </div>
            </aside>
        </>
    );
};

export default Sidebar;
