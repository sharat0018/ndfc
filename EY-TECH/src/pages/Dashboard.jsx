import React from 'react';
import CreditCard from '../components/dashboard/CreditCard';
import AccountSummary from '../components/dashboard/AccountSummary';
import ExpenditureChart from '../components/dashboard/ExpenditureChart';
import QuickActions from '../components/dashboard/QuickActions';
import styles from './Dashboard.module.css';
import { motion } from 'framer-motion';

const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
        opacity: 1,
        transition: {
            staggerChildren: 0.1
        }
    }
};

const itemVariants = {
    hidden: { y: 20, opacity: 0 },
    visible: { y: 0, opacity: 1 }
};

const Dashboard = ({ currentUser }) => {
    return (
        <motion.div
            className={styles.dashboard}
            variants={containerVariants}
            initial="hidden"
            animate="visible"
        >
            <div className={styles.leftColumn}>
                <motion.section variants={itemVariants}>
                    <CreditCard currentUser={currentUser} />
                </motion.section>

                <motion.section variants={itemVariants}>
                    <QuickActions currentUser={currentUser} />
                </motion.section>

                <motion.section variants={itemVariants}>
                    <AccountSummary currentUser={currentUser} />
                </motion.section>
            </div>

            <div className={styles.rightColumn}>
                <motion.section variants={itemVariants} className={styles.chartSection}>
                    <ExpenditureChart currentUser={currentUser} />
                </motion.section>

                {/* Placeholder for future widgets or ads */}
                <motion.section variants={itemVariants} className={styles.promoCard}>
                    <h3>Special Offer</h3>
                    <p>Get 5% cashback on all dining expenses this weekend!</p>
                </motion.section>
            </div>
        </motion.div>
    );
};

export default Dashboard;
