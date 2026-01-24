import React from 'react';
import { PiggyBank, Coins, Landmark } from 'lucide-react';
import styles from './InvestmentsComponents.module.css';

const OtherProducts = ({ filter }) => {
    const products = [
        { category: 'fds', type: 'Fixed Deposit', name: 'SBI Classic FD', value: '₹5,000', interest: '7.1%', icon: Landmark, color: '#ef4444' },
        { category: 'sips', type: 'SIP', name: 'Monthly Savings', value: '₹250/mo', interest: 'Next: 5th', icon: PiggyBank, color: '#8b5cf6' },
        { category: 'gold', type: 'Digital Gold', name: '24K Gold Locker', value: '4.5g', interest: '+₹124 (2%)', icon: Coins, color: '#eab308' },
    ];

    const filteredProducts = filter
        ? products.filter(p => p.category === filter || (filter === 'sips' && p.category === 'sips')) // Logic stub
        : products;

    // If specific filter selects nothing (e.g. FDs wrapper), show all FDs. For simplicity here filtering by category.

    return (
        <section className={styles.section}>
            <div className={styles.sectionHeader}>
                <h2>Other Products</h2>
            </div>

            <div className={styles.cardGrid}>
                {filteredProducts.map((prod, idx) => (
                    <div key={idx} className={styles.card}>
                        <div className={styles.cardTop}>
                            <div className={styles.iconBox} style={{ background: prod.color }}>
                                <prod.icon size={20} color="white" />
                            </div>
                            <span className={styles.badge}>{prod.type}</span>
                        </div>

                        <h3 className={styles.cardTitle}>{prod.name}</h3>

                        <div className={styles.statsRow}>
                            <div className={styles.stat}>
                                <label>Value</label>
                                <span>{prod.value}</span>
                            </div>
                            <div className={styles.stat}>
                                <label>Info</label>
                                <span>{prod.interest}</span>
                            </div>
                        </div>

                        <div className={styles.actions}>
                            <button className={styles.secondaryBtn} style={{ width: '100%' }}>View Details</button>
                        </div>
                    </div>
                ))}
            </div>
        </section>
    );
};

export default OtherProducts;
