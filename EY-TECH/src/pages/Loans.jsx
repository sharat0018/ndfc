import React from 'react';
import styles from './Loans.module.css';
import LoanCard from '../components/loans/LoanCard';
import ActiveLoan from '../components/loans/ActiveLoan';
import EMICalculator from '../components/loans/EMICalculator';

const Loans = ({ currentUser }) => {
    const availableLoans = [
        { type: 'Home Loan', rate: '8.5%', tenure: '30Y', desc: 'Own your dream home today.' },
        { type: 'Car Loan', rate: '9.2%', tenure: '7Y', desc: 'Drive your dream car.' },
        { type: 'Personal Loan', rate: '11%', tenure: '5Y', desc: 'Instant funds for your needs.' },
        { type: 'Gold Loan', rate: '7.5%', tenure: '3Y', desc: 'Quick cash against gold.' },
    ];

    return (
        <div className={styles.container}>
            <div className={styles.mainColumn}>
                <section>
                    <h2 className={styles.heading}>Active Loans</h2>
                    <div className={styles.activeGrid}>
                        <ActiveLoan customerId={currentUser?.customer_id} currentUser={currentUser} />
                    </div>
                </section>

                <section>
                    <h2 className={styles.heading}>Apply for New Loan</h2>
                    <div className={styles.loansGrid}>
                        {availableLoans.map((loan, idx) => (
                            <LoanCard key={idx} {...loan} currentUser={currentUser} />
                        ))}
                    </div>
                </section>
            </div>

            <div className={styles.sideColumn}>
                <EMICalculator />

                <div className={styles.infoCard}>
                    <h3>Why NeoBank Loans?</h3>
                    <ul>
                        <li>Zero hidden charges</li>
                        <li>Instant approval</li>
                        <li>Minimal documentation</li>
                    </ul>
                </div>
            </div>
        </div>
    );
};

export default Loans;
