import React, { createContext, useContext, useState } from 'react';

const PrivacyContext = createContext();

export const PrivacyProvider = ({ children }) => {
    const [showBalance, setShowBalance] = useState(false);

    const toggleBalance = () => setShowBalance(prev => !prev);

    return (
        <PrivacyContext.Provider value={{ showBalance, toggleBalance }}>
            {children}
        </PrivacyContext.Provider>
    );
};

export const usePrivacy = () => useContext(PrivacyContext);
