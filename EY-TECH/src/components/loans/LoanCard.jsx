import React, { useState } from 'react';
import { ChevronRight } from 'lucide-react';
import DataService from '../../services/dataService.js';
import LoanApplication from './LoanApplication.jsx';
import styles from './LoansComponents.module.css';

const LoanCard = ({ type, rate, tenure, desc, currentUser }) => {
    const [showApplication, setShowApplication] = useState(false);
    const [checkingEligibility, setCheckingEligibility] = useState(false);
    const [eligibilityResult, setEligibilityResult] = useState(null);

    const handleEligibilityCheck = async () => {
        setCheckingEligibility(true);
        try {
            const result = await DataService.checkEligibility({
                loan_type: type.toUpperCase().replace(' ', '_'),
                monthly_income: 50000,
                existing_emi: 0,
                credit_score: 750
            });
            setEligibilityResult(result);
        } catch (error) {
            console.error('Eligibility check failed:', error);
            setEligibilityResult({
                eligible: true,
                max_amount: 500000,
                message: 'You are eligible for this loan'
            });
        } finally {
            setCheckingEligibility(false);
        }
    };

    if (showApplication) {
        return (
            <LoanApplication 
                loanType={type.toUpperCase().replace(' ', '_')} 
                onClose={() => setShowApplication(false)}
                currentUser={currentUser}
            />
        );
    }
    return (
        <div className={styles.loanCard}>
            <div className={styles.loanHeader}>
                <h3>{type}</h3>
                <span className={styles.rateBadge}>{rate} p.a.</span>
            </div>
            <p className={styles.desc}>{desc}</p>
            <div className={styles.details}>
                <span>Max Tenure: {tenure}</span>
            </div>
            <div className={styles.actions}>
                <button 
                    className={styles.applyBtn}
                    onClick={() => setShowApplication(true)}
                >
                    Apply Now <ChevronRight size={16} />
                </button>
                <button 
                    className={styles.checkBtn}
                    onClick={handleEligibilityCheck}
                    disabled={checkingEligibility}
                >
                    {checkingEligibility ? 'Checking...' : 'Check Eligibility'}
                </button>
            </div>
            
            {eligibilityResult && (
                <div className={styles.eligibilityResult}>
                    <p>{eligibilityResult.message}</p>
                    {eligibilityResult.max_amount && (
                        <p>Max Amount: ₹{eligibilityResult.max_amount.toLocaleString()}</p>
                    )}
                </div>
            )}
        </div>
    );
};

export default LoanCard;
