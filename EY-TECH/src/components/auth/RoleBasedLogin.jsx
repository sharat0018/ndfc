import React, { useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import styles from './LoginPage.module.css';

const LoginPage = () => {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const { login, testUsers } = useAuth();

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

    const handleTestLogin = (testEmail) => {
        setEmail(testEmail);
        setPassword('test123'); // Demo password
    };

    return (
        <div className={styles.container}>
            <div className={styles.loginCard}>
                <div className={styles.header}>
                    <h1>NBFC Multi-Agent System</h1>
                    <p>Role-Based Authentication</p>
                </div>

                <form onSubmit={handleSubmit} className={styles.form}>
                    <div className={styles.inputGroup}>
                        <label>Email</label>
                        <input
                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            required
                            placeholder="Enter your email"
                        />
                    </div>

                    <div className={styles.inputGroup}>
                        <label>Password</label>
                        <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                            placeholder="Enter your password"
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

                <div className={styles.testUsers}>
                    <h3>Test Users (Click to auto-fill)</h3>
                    <div className={styles.userGrid}>
                        {Object.entries(testUsers).map(([email, info]) => (
                            <div 
                                key={email} 
                                className={styles.testUser}
                                onClick={() => handleTestLogin(email)}
                            >
                                <div className={styles.role}>{info.role.toUpperCase()}</div>
                                <div className={styles.name}>{info.name}</div>
                                <div className={styles.email}>{email}</div>
                            </div>
                        ))}
                    </div>
                    <p className={styles.hint}>Password for all test users: <strong>test123</strong></p>
                </div>
            </div>
        </div>
    );
};

export default LoginPage;