import React from 'react';
import { Shield, Heart, Car } from 'lucide-react';
import styles from './InvestmentsComponents.module.css';

const Insurance = ({ limit }) => {
    const policies = [
        { type: 'Health', name: 'Family Floater Plan', premium: 500, due: '25 Dec 2024', cover: '50 Lakhs', icon: Heart, color: '#ec4899' },
        { type: 'Auto', name: 'Honda City - OD', premium: 200, due: '12 Jan 2025', cover: '8 Lakhs', icon: Car, color: '#f59e0b' },
        { type: 'Life', name: 'Term Protection', premium: 800, due: '15 Feb 2025', cover: '1 Cr', icon: Shield, color: '#3b82f6' },
    ];

    const displayPolicies = limit ? policies.slice(0, limit) : policies;

    return (
        <section className={styles.section}>
            <div className={styles.sectionHeader}>
                <h2>Insurance</h2>
                {limit && <button className={styles.viewAllBtn}>View All</button>}
            </div>

            <div className={styles.cardGrid}>
                {displayPolicies.map((policy, idx) => (
                    <div key={idx} className={styles.card}>
                        <div className={styles.cardTop}>
                            <div className={styles.iconBox} style={{ background: policy.color }}>
                                <policy.icon size={20} color="white" />
                            </div>
                            <span className={styles.badge}>{policy.type}</span>
                        </div>

                        <h3 className={styles.cardTitle}>{policy.name}</h3>

                        <div className={styles.statsRow}>
                            <div className={styles.stat}>
                                <label>Premium</label>
                                <span>₹{policy.premium}/yr</span>
                            </div>
                            <div className={styles.stat}>
                                <label>Next Due</label>
                                <span>{policy.due}</span>
                            </div>
                        </div>

                        <div className={styles.sipInfo} style={{ background: `${policy.color}15`, color: policy.color }}>
                            <span>Coverage: {policy.cover}</span>
                        </div>

                        <div className={styles.actions}>
                            <button className={styles.primaryBtn} style={{ background: policy.color }}>Pay Premium</button>
                            <button className={styles.secondaryBtn}>Details</button>
                        </div>
                    </div>
                ))}
            </div>
        </section>
    );
};

export default Insurance;
