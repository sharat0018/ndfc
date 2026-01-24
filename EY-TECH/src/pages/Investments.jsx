import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import styles from './Investments.module.css';
import MutualFunds from '../components/investments/MutualFunds';
import Insurance from '../components/investments/Insurance';
import OtherProducts from '../components/investments/OtherProducts';

const tabs = [
    { id: 'all', label: 'All' },
    { id: 'mf', label: 'Mutual Funds' },
    { id: 'insurance', label: 'Insurance' },
    { id: 'sips', label: 'SIPs' },
    { id: 'gold', label: 'Digital Gold' },
];

const Investments = ({ currentUser }) => {
    const [activeTab, setActiveTab] = useState('all');

    return (
        <div className={styles.container}>
            <header className={styles.header}>
                <h1>Investments</h1>
                <div className={styles.tabs}>
                    {tabs.map((tab) => (
                        <button
                            key={tab.id}
                            className={`${styles.tab} ${activeTab === tab.id ? styles.activeTab : ''}`}
                            onClick={() => setActiveTab(tab.id)}
                        >
                            {tab.label}
                            {activeTab === tab.id && (
                                <motion.div
                                    layoutId="activeTab"
                                    className={styles.activeIndicator}
                                />
                            )}
                        </button>
                    ))}
                </div>
            </header>

            <div className={styles.content}>
                <AnimatePresence mode="wait">
                    <motion.div
                        key={activeTab}
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -10 }}
                        transition={{ duration: 0.2 }}
                    >
                        {activeTab === 'all' && (
                            <div className={styles.grid}>
                                <MutualFunds limit={2} currentUser={currentUser} />
                                <Insurance limit={2} currentUser={currentUser} />
                                <OtherProducts currentUser={currentUser} />
                            </div>
                        )}
                        {activeTab === 'mf' && <MutualFunds currentUser={currentUser} />}
                        {activeTab === 'insurance' && <Insurance currentUser={currentUser} />}
                        {(activeTab === 'sips' || activeTab === 'gold') && <OtherProducts filter={activeTab} currentUser={currentUser} />}
                    </motion.div>
                </AnimatePresence>
            </div>
        </div>
    );
};

export default Investments;
