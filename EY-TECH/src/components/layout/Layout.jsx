import React from 'react';
import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';
import Topbar from './Topbar';
import FloatingChatbotButton from '../chatbot/FloatingChatbotButton';
import MobileBottomNav from './MobileBottomNav';
import styles from './Layout.module.css';

const Layout = ({ currentUser, onLogout }) => {
    return (
        <div className={styles.layout}>
            <Sidebar currentUser={currentUser} />
            <div className={styles.mainWrapper}>
                <Topbar currentUser={currentUser} onLogout={onLogout} />
                <main className={styles.content}>
                    <Outlet />
                </main>
            </div>
            <FloatingChatbotButton currentUser={currentUser} />
            <MobileBottomNav />
        </div>
    );
};

export default Layout;
