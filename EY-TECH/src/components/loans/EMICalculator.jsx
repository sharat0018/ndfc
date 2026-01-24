import React, { useState, useEffect } from 'react';
import { Calculator } from 'lucide-react';
import DataService from '../../services/dataService.js';
import styles from './LoansComponents.module.css';

const EMICalculator = () => {
    const [amount, setAmount] = useState(500000);
    const [tenure, setTenure] = useState(60); // months
    const [rate, setRate] = useState(8.5);
    const [emi, setEmi] = useState(0);

    useEffect(() => {
        const calculateEMI = async () => {
            try {
                const response = await DataService.calculateEMI(parseFloat(amount), parseFloat(rate), parseInt(tenure));
                setEmi(response.emi || 0);
            } catch (error) {
                console.error('EMI calculation failed:', error);
                // Fallback calculation
                const r = rate / 12 / 100;
                const calcEmi = amount * r * Math.pow(1 + r, tenure) / (Math.pow(1 + r, tenure) - 1);
                setEmi(Math.round(calcEmi));
            }
        };
        
        if (amount && rate && tenure) {
            calculateEMI();
        }
    }, [amount, tenure, rate]);

    return (
        <div className={styles.calculator}>
            <h3><Calculator size={20} /> EMI Calculator</h3>

            <div className={styles.inputGroup}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
                    <label>Loan Amount</label>
                    <span className={styles.value}>₹{Number(amount).toLocaleString()}</span>
                </div>
                <input
                    type="range"
                    min="10000"
                    max="10000000"
                    step="10000"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                />
            </div>

            <div className={styles.inputGroup}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
                    <label>Tenure (Months)</label>
                    <span className={styles.value}>{tenure}M</span>
                </div>
                <input
                    type="range"
                    min="6"
                    max="360"
                    step="6"
                    value={tenure}
                    onChange={(e) => setTenure(e.target.value)}
                />
            </div>

            <div className={styles.inputGroup}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
                    <label>Interest Rate (%)</label>
                    <span className={styles.value}>{rate}%</span>
                </div>
                <input
                    type="number"
                    min="1"
                    max="20"
                    step="0.1"
                    value={rate}
                    onChange={(e) => setRate(e.target.value)}
                    className={styles.rateInput}
                />
            </div>

            <div className={styles.result}>
                <span style={{ fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>Estimated Monthly Installment</span>
                <span className={styles.emiValue}>₹{emi.toLocaleString()}</span>
            </div>
        </div>
    );
};

export default EMICalculator;
