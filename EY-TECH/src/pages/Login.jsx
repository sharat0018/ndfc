import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './Login.module.css';

const Login = ({ onLogin }) => {
    const [selectedProfile, setSelectedProfile] = useState(null);
    const navigate = useNavigate();

    const testProfiles = [
        {
            id: 'excellent',
            name: 'Rajesh Kumar (Excellent)',
            customer_id: 'CUST001',
            credit_score: 780,
            monthly_income: 75000,
            segment: 'SALARIED',
            description: 'High credit score, stable income',
            color: '#22c55e'
        },
        {
            id: 'moderate',
            name: 'Priya Sharma (Moderate)',
            customer_id: 'CUST002', 
            credit_score: 720,
            monthly_income: 45000,
            segment: 'SALARIED',
            description: 'Good credit score, moderate income',
            color: '#f59e0b'
        },
        {
            id: 'poor',
            name: 'Amit Singh (Poor)',
            customer_id: 'CUST003',
            credit_score: 650,
            monthly_income: 25000,
            segment: 'SELF_EMPLOYED',
            description: 'Low credit score, irregular income',
            color: '#ef4444'
        }
    ];

    const handleLogin = (profile) => {
        localStorage.setItem('currentUser', JSON.stringify(profile));
        onLogin(profile);
        navigate('/');
    };

    return (
        <div className={styles.container}>
            <div className={styles.loginCard}>
                <h1>NBFC Multi-Agent System</h1>
                <p>Select a test profile to continue</p>
                
                <div className={styles.profiles}>
                    {testProfiles.map(profile => (
                        <div 
                            key={profile.id}
                            className={styles.profileCard}
                            onClick={() => handleLogin(profile)}
                            style={{ borderColor: profile.color }}
                        >
                            <div className={styles.profileHeader}>
                                <div 
                                    className={styles.profileIcon}
                                    style={{ backgroundColor: profile.color }}
                                >
                                    {profile.name.charAt(0)}
                                </div>
                                <div>
                                    <h3>{profile.name}</h3>
                                    <p>{profile.description}</p>
                                </div>
                            </div>
                            <div className={styles.profileStats}>
                                <div>Credit Score: <strong>{profile.credit_score}</strong></div>
                                <div>Income: <strong>₹{profile.monthly_income.toLocaleString()}</strong></div>
                                <div>Segment: <strong>{profile.segment}</strong></div>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
};

export default Login;