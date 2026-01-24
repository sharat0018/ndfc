import React, { useState } from 'react';
import { useAuth } from '../../context/CustomerAuth';
import styles from './CustomerLogin.module.css';

const CustomerLogin = () => {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const { login, customerProfiles } = useAuth();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            await login(email, password);
        } catch (error) {
            setError('Invalid credentials. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const handleQuickLogin = (customerEmail) => {
        setEmail(customerEmail);
        setPassword('test123');
    };

    return (
        <div className={styles.container}>
            <div className={styles.loginCard}>
                <div className={styles.header}>
                    <h1>NBFC Customer Portal</h1>
                    <p>Test different customer scenarios</p>
                </div>

                <form onSubmit={handleSubmit} className={styles.form}>
                    <div className={styles.inputGroup}>
                        <label>Email</label>
                        <input
                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            required
                            placeholder="Enter customer email"
                        />
                    </div>

                    <div className={styles.inputGroup}>
                        <label>Password</label>
                        <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                            placeholder="Enter password"
                        />
                    </div>

                    {error && <div className={styles.error}>{error}</div>}

                    <button 
                        type="submit" 
                        className={styles.loginBtn}
                        disabled={loading}
                    >
                        {loading ? 'Logging in...' : 'Login'}
                    </button>
                </form>

                <div className={styles.testCustomers}>
                    <h3>Test Customer Profiles (Click to login)</h3>
                    <div className={styles.customerGrid}>
                        {Object.entries(customerProfiles).map(([email, profile]) => (
                            <div 
                                key={email} 
                                className={styles.customerCard}
                                onClick={() => handleQuickLogin(email)}
                            >
                                <div className={styles.name}>{profile.name}</div>
                                <div className={styles.income}>₹{profile.monthly_income.toLocaleString()}/month</div>
                                <div className={styles.credit}>Credit: {profile.credit_score}</div>
                                <div className={styles.situation}>{profile.situation}</div>
                                <div className={styles.email}>{email}</div>
                            </div>
                        ))}
                    </div>
                    <p className={styles.hint}>Password for all customers: <strong>test123</strong></p>
                </div>
            </div>
        </div>
    );
};

export default CustomerLogin;