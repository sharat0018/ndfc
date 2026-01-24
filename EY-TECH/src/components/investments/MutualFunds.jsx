import React, { useState, useEffect } from 'react';
import { TrendingUp, ArrowUpRight } from 'lucide-react';
import DataService from '../../services/dataService.js';
import styles from './InvestmentsComponents.module.css';

const MutualFunds = ({ limit, currentUser }) => {
    const [funds, setFunds] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchMutualFunds = async () => {
            try {
                const response = await DataService.serviceRequest({
                    intent_type: 'MUTUAL_FUNDS',
                    sector: 'WEALTH',
                    customer_id: currentUser?.customer_id,
                        channel: 'WEB'
                });
                if (response.mutual_funds) {
                    setFunds(response.mutual_funds);
                } else {
                    // User-specific fund values based on income
                    const baseInvestment = Math.floor((currentUser?.monthly_income || 50000) * 0.2);
                    setFunds([
                        { name: 'Bluechip Equity Fund', type: 'Equity', value: baseInvestment, returns: 15.4, sip: Math.floor(baseInvestment * 0.04) },
                        { name: 'Liquid Debt Fund', type: 'Debt', value: Math.floor(baseInvestment * 0.4), returns: 6.2, sip: 0 },
                        { name: 'Hybrid Growth Fund', type: 'Hybrid', value: Math.floor(baseInvestment * 0.7), returns: 10.8, sip: Math.floor(baseInvestment * 0.08) },
                    ]);
                }
            } catch (error) {
                console.error('Failed to fetch mutual funds:', error);
                // User-specific fallback
                const baseInvestment = Math.floor((currentUser?.monthly_income || 50000) * 0.2);
                setFunds([
                    { name: 'Bluechip Equity Fund', type: 'Equity', value: baseInvestment, returns: 15.4, sip: Math.floor(baseInvestment * 0.04) },
                    { name: 'Liquid Debt Fund', type: 'Debt', value: Math.floor(baseInvestment * 0.4), returns: 6.2, sip: 0 },
                    { name: 'Hybrid Growth Fund', type: 'Hybrid', value: Math.floor(baseInvestment * 0.7), returns: 10.8, sip: Math.floor(baseInvestment * 0.08) },
                ]);
            } finally {
                setLoading(false);
            }
        };

        if (currentUser) {
            fetchMutualFunds();
        }
    }, [currentUser]);

    if (loading) {
        return <div className={styles.section}>Loading mutual funds...</div>;
    }

    const displayFunds = limit ? funds.slice(0, limit) : funds;

    return (
        <section className={styles.section}>
            <div className={styles.sectionHeader}>
                <h2>Mutual Funds</h2>
                {limit && <button className={styles.viewAllBtn}>View All</button>}
            </div>

            <div className={styles.cardGrid}>
                {displayFunds.map((fund, idx) => (
                    <div key={idx} className={styles.card}>
                        <div className={styles.cardTop}>
                            <div className={styles.iconBox}>
                                <TrendingUp size={20} color="white" />
                            </div>
                            <span className={styles.badge}>{fund.type}</span>
                        </div>

                        <h3 className={styles.cardTitle}>{fund.name}</h3>

                        <div className={styles.statsRow}>
                            <div className={styles.stat}>
                                <label>Current Value</label>
                                <span>₹{fund.value.toLocaleString()}</span>
                            </div>
                            <div className={styles.stat}>
                                <label>Returns (1Y)</label>
                                <span className={styles.positive}>+{fund.returns}% <ArrowUpRight size={12} /></span>
                            </div>
                        </div>

                        {fund.sip > 0 && (
                            <div className={styles.sipInfo}>
                                <span>Monthly SIP: ₹{fund.sip}</span>
                            </div>
                        )}

                        <div className={styles.actions}>
                            <button 
                                className={styles.primaryBtn}
                                onClick={() => alert(`Investing more in ${fund.name}`)}
                            >
                                Invest More
                            </button>
                            <button 
                                className={styles.secondaryBtn}
                                onClick={() => alert(`${fund.name} details`)}
                            >
                                Details
                            </button>
                        </div>
                    </div>
                ))}
            </div>
        </section>
    );
};

export default MutualFunds;
