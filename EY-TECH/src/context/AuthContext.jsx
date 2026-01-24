import React, { createContext, useContext, useState, useEffect } from 'react';
import { auth } from '../services/firebase';
import { signInWithEmailAndPassword, signOut, onAuthStateChanged } from 'firebase/auth';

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
    const [userRole, setUserRole] = useState(null);
    const [loading, setLoading] = useState(true);

    // Test users for different roles
    const testUsers = {
        'admin@nbfc.com': {
            role: 'admin',
            name: 'System Admin',
            permissions: ['read', 'write', 'delete', 'manage_users']
        },
        'agent@nbfc.com': {
            role: 'agent', 
            name: 'Loan Agent',
            permissions: ['read', 'write', 'customer_interaction']
        },
        'underwriter@nbfc.com': {
            role: 'underwriter',
            name: 'Risk Underwriter', 
            permissions: ['read', 'write', 'risk_assessment']
        },
        'customer@nbfc.com': {
            role: 'customer',
            name: 'Customer User',
            permissions: ['read_own_data']
        }
    };

    const login = async (email, password) => {
        try {
            // For demo, use simple email/password validation
            const userInfo = testUsers[email];
            if (!userInfo) {
                throw new Error('User not found');
            }

            // Simulate Firebase auth
            const mockUser = {
                uid: email.split('@')[0],
                email: email,
                displayName: userInfo.name
            };

            setCurrentUser(mockUser);
            setUserRole(userInfo.role);
            
            // Store in localStorage for persistence
            localStorage.setItem('nbfc_user', JSON.stringify(mockUser));
            localStorage.setItem('nbfc_role', userInfo.role);
            
            return { user: mockUser, role: userInfo.role };
        } catch (error) {
            throw error;
        }
    };

    const logout = async () => {
        setCurrentUser(null);
        setUserRole(null);
        localStorage.removeItem('nbfc_user');
        localStorage.removeItem('nbfc_role');
    };

    useEffect(() => {
        // Check for stored user on app load
        const storedUser = localStorage.getItem('nbfc_user');
        const storedRole = localStorage.getItem('nbfc_role');
        
        if (storedUser && storedRole) {
            setCurrentUser(JSON.parse(storedUser));
            setUserRole(storedRole);
        }
        
        setLoading(false);
    }, []);

    const value = {
        currentUser,
        userRole,
        login,
        logout,
        testUsers
    };

    return (
        <AuthContext.Provider value={value}>
            {!loading && children}
        </AuthContext.Provider>
    );
};