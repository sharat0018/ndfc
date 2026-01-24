import React, { useState, useEffect } from 'react';
import { usePrivacy } from '../../context/PrivacyContext';
import { Eye, EyeOff, TrendingUp, TrendingDown } from 'lucide-react';
import DataService from '../../services/dataService.js';
import styles from './AccountSummary.module.css';

const AccountSummary = ({ currentUser }) => {
    const { showBalance, toggleBalance } = usePrivacy();
    const [accounts, setAccounts] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchAccountData = async () => {
            try {
                const data = await DataService.getAccountSummary(currentUser?.customer_id);
                if (data.accounts) {
                    setAccounts(data.accounts);
                } else {
                    // Use user-specific data
                    const baseAmount = currentUser?.monthly_income * 2.5 || 50000;
                    const savingsAmount = baseAmount;
                    const currentAmount = baseAmount * 0.15;
                    setAccounts([
                        { 
                            type: 'Savings Account', 
                            masked: `**** ${currentUser?.customer_id?.slice(-4) || '0001'}`, 
                            amount: savingsAmount, 
                            trend: '+8.2%', 
                            isPositive: true 
                        },
                        { 
                            type: 'Current Account', 
                            masked: `**** ${(parseInt(currentUser?.customer_id?.slice(-4) || '0001') + 1111).toString().slice(-4)}`, 
                            amount: currentAmount, 
                            trend: '+2.1%', 
                            isPositive: true 
                        },
                    ]);
                }
            } catch (error) {
                console.error('Error fetching account data:', error);
                const baseAmount = currentUser?.monthly_income * 2.5 || 50000;
                setAccounts([
                    { type: 'Savings Account', masked: '**** 4321', amount: baseAmount, trend: '+12%', isPositive: true },
                    { type: 'Current Account', masked: '**** 8765', amount: baseAmount * 0.1, trend: '-5%', isPositive: false },
                ]);
            } finally {
                setLoading(false);
            }
        };

        if (currentUser) {
            fetchAccountData();
        }
    }, [currentUser]);

    const formatCurrency = (amount) => {
        return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' }).format(amount);
    };

    const totalBalance = accounts.reduce((acc, curr) => acc + curr.amount, 0);

    if (loading) {
        return (
            <div className={styles.container}>
                <div className={styles.header}>
                    <h3>Total Balance</h3>
                    <button className={styles.toggleBtn} onClick={toggleBalance}>
                        {showBalance ? <EyeOff size={18} /> : <Eye size={18} />}
                    </button>
                </div>
                <div className={styles.totalAmount}>Loading...</div>
            </div>
        );
    }

    return (
        <div className={styles.container}>
            <div className={styles.header}>
                <h3>Total Balance</h3>
                <button className={styles.toggleBtn} onClick={toggleBalance}>
                    {showBalance ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
            </div>

            <div className={styles.totalAmount}>
                {showBalance ? formatCurrency(totalBalance) : '********'}
                <span className={styles.visibilityTag}>
                    {showBalance ? 'Visible' : 'Hidden'}
                </span>
            </div>

            <div className={styles.grid}>
                {accounts.map((acc, index) => (
                    <div key={index} className={styles.card}>
                        <div className={styles.cardHeader}>
                            <span className={styles.accType}>{acc.type}</span>
                            <span className={styles.accNum}>{acc.masked}</span>
                        </div>
                        <div className={styles.accAmount}>
                            {showBalance ? formatCurrency(acc.amount) : '****'}
                        </div>
                        <div className={`${styles.trend} ${acc.isPositive ? styles.positive : styles.negative}`}>
                            {acc.isPositive ? <TrendingUp size={14} /> : <TrendingDown size={14} />}
                            <span>{acc.trend}</span>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default AccountSummary;
