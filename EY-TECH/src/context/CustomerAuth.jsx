import React, { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext();

export const useAuth = () => {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error('useAuth must be used within an AuthProvider');
    }
    return context;
};

export const AuthProvider = ({ children }) => {
    const [currentUser, setCurrentUser] = useState(null);
    const [loading, setLoading] = useState(true);

    // 5 Customer profiles with different financial situations
    const customerProfiles = {
        'customer1@test.com': {
            name: 'Rajesh Kumar (Excellent)',
            monthly_income: 75000,
            credit_score: 780,
            segment: 'SALARIED',
            customer_id: 'CUST001',
            situation: 'High income, excellent credit - Premium customer'
        },
        'customer2@test.com': {
            name: 'Priya Sharma (Good)',
            monthly_income: 45000,
            credit_score: 720,
            segment: 'SALARIED',
            customer_id: 'CUST002',
            situation: 'Medium income, good credit - Standard customer'
        },
        'customer3@test.com': {
            name: 'Amit Patel (Fair)',
            monthly_income: 35000,
            credit_score: 650,
            segment: 'SELF_EMPLOYED',
            customer_id: 'CUST003',
            situation: 'Lower income, fair credit - Needs careful assessment'
        },
        'customer4@test.com': {
            name: 'Sunita Reddy (Premium)',
            monthly_income: 120000,
            credit_score: 800,
            segment: 'PROFESSIONAL',
            customer_id: 'CUST004',
            situation: 'Very high income, premium credit - VIP customer'
        },
        'customer5@test.com': {
            name: 'Vikram Singh (Risky)',
            monthly_income: 25000,
            credit_score: 580,
            segment: 'SALARIED',
            customer_id: 'CUST005',
            situation: 'Low income, poor credit - High risk customer'
        }
    };

    const login = async (email, password) => {
        try {
            const customerInfo = customerProfiles[email];
            if (!customerInfo || password !== 'test123') {
                throw new Error('Invalid credentials');
            }

            setCurrentUser(customerInfo);
            localStorage.setItem('currentUser', JSON.stringify(customerInfo));
            
            return customerInfo;
        } catch (error) {
            throw error;
        }
    };

    const logout = async () => {
        setCurrentUser(null);
        localStorage.removeItem('currentUser');
    };

    useEffect(() => {
        const storedUser = localStorage.getItem('currentUser');
        if (storedUser) {
            setCurrentUser(JSON.parse(storedUser));
        }
        setLoading(false);
    }, []);

    const value = {
        currentUser,
        login,
        logout,
        customerProfiles
    };

    return (
        <AuthContext.Provider value={value}>
            {!loading && children}
        </AuthContext.Provider>
    );
};