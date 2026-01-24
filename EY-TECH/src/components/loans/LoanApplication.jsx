import React, { useState } from 'react';
import DataService from '../../services/dataService.js';
import { LOAN_TYPES, CUSTOMER_SEGMENTS } from '../../services/constants.js';
import styles from './LoansComponents.module.css';

const LoanApplication = ({ loanType, onClose, currentUser }) => {
    const [formData, setFormData] = useState({
        amount: 100000,
        tenure_months: 12,
        purpose: '',
        applicant: {
            customer_id: currentUser?.customer_id || 'CUST001',
            name: currentUser?.name || 'User',
            age: 30,
            segment: currentUser?.segment || 'SALARIED',
            monthly_income: currentUser?.monthly_income || 50000,
            existing_emi: 0,
            employment_type: currentUser?.segment === 'SALARIED' ? 'salaried' : 'self_employed',
            job_tenure_months: 24,
            salary_stable: true,
            balance_trend: 'stable'
        },
        bureau: {
            customer_id: currentUser?.customer_id || 'CUST001',
            credit_score: currentUser?.credit_score || 750,
            dpd_months: 0,
            bounce_count: 0,
            recent_delinquency: false,
            pre_approved_limit: currentUser?.monthly_income * 10 || 200000
        }
    });
    
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        
        try {
            const applicationData = {
                type: loanType,
                ...formData
            };
            
            const response = await DataService.applyLoan(applicationData);
            setResult(response);
        } catch (error) {
            console.error('Loan application failed:', error);
            setResult({
                status: 'ERROR',
                message: 'Application failed. Please try again.'
            });
        } finally {
            setLoading(false);
        }
    };

    const handleInputChange = (field, value) => {
        if (field.includes('.')) {
            const [parent, child] = field.split('.');
            setFormData(prev => ({
                ...prev,
                [parent]: {
                    ...prev[parent],
                    [child]: value
                }
            }));
        } else {
            setFormData(prev => ({
                ...prev,
                [field]: value
            }));
        }
    };

    if (result) {
        return (
            <div className={styles.applicationResult}>
                <h3>Application Status</h3>
                <div className={`${styles.statusBadge} ${styles[result.status?.toLowerCase()]}`}>
                    {result.status}
                </div>
                <p>{result.message}</p>
                {result.loan_id && <p>Loan ID: {result.loan_id}</p>}
                <button onClick={onClose} className={styles.closeBtn}>Close</button>
            </div>
        );
    }

    return (
        <div className={styles.applicationForm}>
            <h3>Apply for {loanType.replace('_', ' ')}</h3>
            
            <form onSubmit={handleSubmit}>
                <div className={styles.formGroup}>
                    <label>Loan Amount (₹)</label>
                    <input
                        type="number"
                        value={formData.amount}
                        onChange={(e) => handleInputChange('amount', parseFloat(e.target.value))}
                        min="10000"
                        max="10000000"
                        required
                    />
                </div>

                <div className={styles.formGroup}>
                    <label>Tenure (Months)</label>
                    <input
                        type="number"
                        value={formData.tenure_months}
                        onChange={(e) => handleInputChange('tenure_months', parseInt(e.target.value))}
                        min="6"
                        max="360"
                        required
                    />
                </div>

                <div className={styles.formGroup}>
                    <label>Purpose</label>
                    <input
                        type="text"
                        value={formData.purpose}
                        onChange={(e) => handleInputChange('purpose', e.target.value)}
                        placeholder="Purpose of loan"
                    />
                </div>

                <div className={styles.formGroup}>
                    <label>Monthly Income (₹)</label>
                    <input
                        type="number"
                        value={formData.applicant.monthly_income}
                        onChange={(e) => handleInputChange('applicant.monthly_income', parseFloat(e.target.value))}
                        min="10000"
                        required
                    />
                </div>

                <div className={styles.formGroup}>
                    <label>Existing EMI (₹)</label>
                    <input
                        type="number"
                        value={formData.applicant.existing_emi}
                        onChange={(e) => handleInputChange('applicant.existing_emi', parseFloat(e.target.value))}
                        min="0"
                    />
                </div>

                <div className={styles.formActions}>
                    <button type="button" onClick={onClose} className={styles.cancelBtn}>
                        Cancel
                    </button>
                    <button type="submit" disabled={loading} className={styles.submitBtn}>
                        {loading ? 'Processing...' : 'Apply Now'}
                    </button>
                </div>
            </form>
        </div>
    );
};

export default LoanApplication;