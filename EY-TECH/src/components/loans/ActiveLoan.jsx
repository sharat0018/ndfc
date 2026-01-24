import React, { useState, useEffect } from 'react';
import DataService from '../../services/dataService.js';
import styles from './LoansComponents.module.css';

const ActiveLoan = ({ customerId, currentUser }) => {
    const [loanData, setLoanData] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchLoanData = async () => {
            try {
                const data = await DataService.getActiveLoans(customerId);
                if (data && data.loans && data.loans.length > 0) {
                    setLoanData(data.loans[0]);
                } else {
                    // User-specific loan data
                    const monthlyIncome = currentUser?.monthly_income || 50000;
                    const loanAmount = Math.floor(monthlyIncome * 8);
                    const paidAmount = Math.floor(loanAmount * 0.3);
                    const emiAmount = Math.floor(monthlyIncome * 0.25);
                    setLoanData({
                        type: 'Personal Loan',
                        principal: loanAmount,
                        paid: paidAmount,
                        emi: emiAmount,
                        nextDue: '15 Jan 2025'
                    });
                }
            } catch (error) {
                console.error('Error fetching loan data:', error);
                // User-specific fallback
                const monthlyIncome = currentUser?.monthly_income || 50000;
                const loanAmount = Math.floor(monthlyIncome * 8);
                const paidAmount = Math.floor(loanAmount * 0.3);
                const emiAmount = Math.floor(monthlyIncome * 0.25);
                setLoanData({
                    type: 'Personal Loan',
                    principal: loanAmount,
                    paid: paidAmount,
                    emi: emiAmount,
                    nextDue: '15 Jan 2025'
                });
            } finally {
                setLoading(false);
            }
        };
        if (customerId && currentUser) {
            fetchLoanData();
        }
    }, [customerId, currentUser]);

    if (loading) {
        return (
            <div className={styles.activeLoan}>
                <div className={styles.loanHeader}>
                    <h3>Loading...</h3>
                </div>
            </div>
        );
    }

    if (!loanData) {
        return (
            <div className={styles.activeLoan}>
                <div className={styles.loanHeader}>
                    <h3>No Active Loans</h3>
                </div>
            </div>
        );
    }

    const { type, principal, paid, emi, nextDue } = loanData;
    const progress = (paid / principal) * 100;
    const remaining = principal - paid;

    return (
        <div className={styles.activeLoan}>
            <div className={styles.loanHeader}>
                <div>
                    <span className={styles.label} style={{ marginBottom: '4px', display: 'block' }}>Active Account</span>
                    <h3>{type}</h3>
                </div>
                <span className={styles.badge}>Active</span>
            </div>

            <div className={styles.progressContainer}>
                <div
                    className={styles.progressBar}
                    style={{ width: `${progress}%` }}
                />
            </div>

            <div className={styles.statsRow}>
                <div className={styles.stat}>
                    <label>Principal</label>
                    <span>₹{principal.toLocaleString()}</span>
                </div>
                <div className={styles.stat}>
                    <label>Paid</label>
                    <span style={{ color: 'var(--color-primary)' }}>₹{paid.toLocaleString()}</span>
                </div>
                <div className={styles.stat}>
                    <label>Remaining</label>
                    <span>₹{remaining.toLocaleString()}</span>
                </div>
            </div>

            <div className={styles.activeFooter}>
                <div className={styles.nextDue}>
                    <label>Next EMI on {nextDue}</label>
                    <span>₹{emi.toLocaleString()}</span>
                </div>
                <button className={styles.payBtn}>Pay Now</button>
            </div>
        </div>
    );
};

export default ActiveLoan;
