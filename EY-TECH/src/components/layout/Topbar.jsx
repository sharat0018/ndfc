import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Search, Bell, Menu, LogOut } from 'lucide-react';
import styles from './Topbar.module.css';

const Topbar = ({ currentUser, onLogout }) => {
    const [showUserMenu, setShowUserMenu] = useState(false);
    return (
        <header className={styles.topbar}>
            {/* Removed Hamburger for Bottom Nav Layout */}
            <div className={styles.searchContainer}>
                <Search className={styles.searchIcon} size={20} />
                <input
                    type="text"
                    placeholder="Search for loans, investments, etc..."
                    className={styles.searchInput}
                />
            </div>

            <div className={styles.actions}>
                <Link to="/notifications" className={styles.iconBtn}>
                    <Bell size={20} />
                    <span className={styles.badge} />
                </Link>

                <div className={styles.profileContainer}>
                    <div 
                        className={styles.profile}
                        onClick={() => setShowUserMenu(!showUserMenu)}
                    >
                        <div className={styles.avatar}>
                            {currentUser?.name?.charAt(0) || 'U'}
                        </div>
                        <div className={styles.userInfo}>
                            <span className={styles.userName}>{currentUser?.name || 'User'}</span>
                            <span className={styles.userRole}>₹{currentUser?.monthly_income?.toLocaleString()} | {currentUser?.segment}</span>
                        </div>
                    </div>
                    {showUserMenu && (
                        <div className={styles.userMenu}>
                            <Link to="/profile" className={styles.menuItem}>
                                Profile
                            </Link>
                            <button onClick={onLogout} className={styles.menuItem}>
                                <LogOut size={16} /> Logout
                            </button>
                        </div>
                    )}
                </div>
            </div>
        </header>
    );
};

export default Topbar;
