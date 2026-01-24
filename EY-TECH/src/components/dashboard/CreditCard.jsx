import React, { useState, useEffect } from 'react';
import { Eye, EyeOff, Wifi } from 'lucide-react';
import { motion } from 'framer-motion';
import DataService from '../../services/dataService.js';
import styles from './CreditCard.module.css';

const CreditCard = ({ currentUser }) => {
    const [isFlipped, setIsFlipped] = useState(false);
    const [showBalance, setShowBalance] = useState(false);

    const [cardData, setCardData] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchCardData = async () => {
            try {
                const response = await DataService.getAccountSummary(currentUser?.customer_id);
                if (response.card_details) {
                    setCardData(response.card_details);
                } else {
                    // Generate user-specific card data
                    const cardNumber = `4589 •••• •••• ${currentUser?.customer_id?.slice(-4) || '9012'}`;
                    const balance = (currentUser?.monthly_income * 0.3) || 12450;
                    setCardData({
                        holder: currentUser?.name?.toUpperCase() || 'USER',
                        number: cardNumber,
                        network: 'VISA',
                        expiry: '12/28',
                        cvv: '123',
                        balance: `₹${balance.toLocaleString()}`
                    });
                }
            } catch (error) {
                console.error('Failed to fetch card data:', error);
                // Fallback with user data
                const cardNumber = `4589 •••• •••• ${currentUser?.customer_id?.slice(-4) || '9012'}`;
                const balance = (currentUser?.monthly_income * 0.3) || 12450;
                setCardData({
                    holder: currentUser?.name?.toUpperCase() || 'USER',
                    number: cardNumber,
                    network: 'VISA',
                    expiry: '12/28',
                    cvv: '123',
                    balance: `₹${balance.toLocaleString()}`
                });
            } finally {
                setLoading(false);
            }
        };

        if (currentUser) {
            fetchCardData();
        }
    }, [currentUser]);

    if (loading || !cardData) {
        return (
            <div className={styles.container}>
                <div className={styles.header}>
                    <h3>My Cards</h3>
                </div>
                <div className={styles.scene}>
                    <div className={styles.card}>Loading...</div>
                </div>
            </div>
        );
    }

    return (
        <div className={styles.container}>
            <div className={styles.header}>
                <h3>My Cards</h3>
                <button
                    className={styles.privacyBtn}
                    onClick={() => setShowBalance(!showBalance)}
                >
                    {showBalance ? <EyeOff size={16} /> : <Eye size={16} />}
                    <span>{showBalance ? 'Hide Balance' : 'Show Balance'}</span>
                </button>
            </div>

            <div
                className={styles.scene}
                onClick={() => setIsFlipped(!isFlipped)}
            >
                <motion.div
                    className={styles.card}
                    initial={false}
                    animate={{ rotateY: isFlipped ? 180 : 0 }}
                    transition={{ duration: 0.6, type: 'spring', stiffness: 260, damping: 20 }}
                    style={{ transformStyle: 'preserve-3d' }}
                >
                    {/* Front Face */}
                    <div className={`${styles.cardFace} ${styles.cardFront}`}>
                        <div className={styles.cardTop}>
                            <Wifi className={styles.chip} size={24} style={{ transform: 'rotate(90deg)' }} />
                            <div className={styles.cardType}>{cardData.network}</div>
                        </div>

                        <div className={styles.cardNumber}>
                            {cardData.number}
                        </div>

                        <div className={styles.cardBottom}>
                            <div className={styles.cardInfo}>
                                <span className={styles.label}>Card Holder</span>
                                <span className={styles.value}>{cardData.holder}</span>
                            </div>
                            <div className={styles.cardInfo}>
                                <span className={styles.label}>Expires</span>
                                <span className={styles.value}>{cardData.expiry}</span>
                            </div>
                        </div>

                        {showBalance && (
                            <div className={styles.cardBalance}>
                                {cardData.balance}
                            </div>
                        )}
                    </div>

                    {/* Back Face */}
                    <div
                        className={`${styles.cardFace} ${styles.cardBack}`}
                        style={{ transform: 'rotateY(180deg)' }}
                    >
                        <div className={styles.magneticStrip} />
                        <div className={styles.signatureRow}>
                            <div className={styles.signature}>Authorized Signature</div>
                            <div className={styles.cvvBox}>
                                <span className={styles.cvvLabel}>CVV</span>
                                <span className={styles.cvvValue}>{showBalance ? cardData.cvv : '•••'}</span>
                            </div>
                        </div>
                        <div className={styles.backText}>
                            This card is property of NeoBank. If found, please return to any branch or call support.
                        </div>
                    </div>
                </motion.div>
            </div>

            <p className={styles.hint}>Tap card to flip</p>
        </div>
    );
};

export default CreditCard;
