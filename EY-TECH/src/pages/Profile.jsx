import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { User, ShieldCheck, CreditCard, Download, Edit2, Mail, Phone, MapPin, Settings } from 'lucide-react';
import DataService from '../services/dataService.js';
import styles from './Profile.module.css';

const Profile = ({ currentUser }) => {
    const [profileData, setProfileData] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchProfileData = async () => {
            try {
                const response = await DataService.serviceRequest({
                    intent_type: 'PROFILE_DATA',
                    sector: 'SERVICE',
                    customer_id: currentUser?.customer_id,
                        channel: 'WEB'
                });
                setProfileData(response.profile || {
                    email: `${currentUser?.name?.toLowerCase().replace(' ', '.')}@example.com`,
                    phone: '+91 98765 43210',
                    address: 'Mumbai, Maharashtra',
                    pan: `${currentUser?.customer_id?.slice(-4)}****F`,
                    aadhaar: `**** **** ${currentUser?.customer_id?.slice(-4)}`,
                    dob: '15 Aug 1990',
                    account_number: `1234 5678 ${currentUser?.customer_id?.slice(-4)}`,
                    ifsc: 'NBFC0001234'
                });
            } catch (error) {
                console.error('Failed to fetch profile data:', error);
                setProfileData({
                    email: `${currentUser?.name?.toLowerCase().replace(' ', '.')}@example.com`,
                    phone: '+91 98765 43210',
                    address: 'Mumbai, Maharashtra',
                    pan: `${currentUser?.customer_id?.slice(-4)}****F`,
                    aadhaar: `**** **** ${currentUser?.customer_id?.slice(-4)}`,
                    dob: '15 Aug 1990',
                    account_number: `1234 5678 ${currentUser?.customer_id?.slice(-4)}`,
                    ifsc: 'NBFC0001234'
                });
            } finally {
                setLoading(false);
            }
        };

        if (currentUser) {
            fetchProfileData();
        }
    }, [currentUser]);

    if (loading) {
        return <div className={styles.container}>Loading profile...</div>;
    }
    return (
        <div className={styles.container}>
            <div className={styles.header}>
                <div className={styles.cover} />
                <div className={styles.profileSection}>
                    <div className={styles.avatarLarge}>{currentUser?.name?.charAt(0) || 'U'}</div>
                    <div className={styles.nameSection}>
                        <h1>{currentUser?.name || 'User'}</h1>
                        <p className={styles.username}>@{currentUser?.customer_id?.toLowerCase()} • {currentUser?.segment} Member</p>
                    </div>
                    <button className={styles.editBtn}>
                        <Edit2 size={16} /> Edit
                    </button>
                    <Link to="/settings" className={styles.settingsBtn}>
                        <Settings size={16} /> Settings
                    </Link>
                </div>
            </div>

            <div className={styles.grid}>
                <div className={styles.leftCol}>
                    <section className={styles.card}>
                        <h2>Personal Information</h2>
                        <div className={styles.infoList}>
                            <div className={styles.infoItem}>
                                <Mail size={18} className={styles.icon} />
                                <div>
                                    <label>Email</label>
                                    <p>{profileData?.email}</p>
                                </div>
                            </div>
                            <div className={styles.infoItem}>
                                <Phone size={18} className={styles.icon} />
                                <div>
                                    <label>Phone</label>
                                    <p>{profileData?.phone}</p>
                                </div>
                            </div>
                            <div className={styles.infoItem}>
                                <MapPin size={18} className={styles.icon} />
                                <div>
                                    <label>Address</label>
                                    <p>{profileData?.address}</p>
                                </div>
                            </div>
                            <div className={styles.infoItem}>
                                <User size={18} className={styles.icon} />
                                <div>
                                    <label>Monthly Income</label>
                                    <p>₹{currentUser?.monthly_income?.toLocaleString()}</p>
                                </div>
                            </div>
                            <div className={styles.infoItem}>
                                <ShieldCheck size={18} className={styles.icon} />
                                <div>
                                    <label>Credit Score</label>
                                    <p>{currentUser?.credit_score}</p>
                                </div>
                            </div>
                        </div>
                    </section>
                </div>

                <div className={styles.rightCol}>
                    <section className={styles.card}>
                        <div className={styles.cardHeader}>
                            <h2>KYC Status</h2>
                            <span className={`${styles.badge} ${styles.verified}`}>Verified <ShieldCheck size={14} /></span>
                        </div>

                        <div className={styles.kycDetails}>
                            <div className={styles.detailRow}>
                                <label>PAN Number</label>
                                <p>{profileData?.pan}</p>
                            </div>
                            <div className={styles.detailRow}>
                                <label>Aadhaar Number</label>
                                <p>{profileData?.aadhaar}</p>
                            </div>
                            <div className={styles.detailRow}>
                                <label>Date of Birth</label>
                                <p>{profileData?.dob}</p>
                            </div>
                        </div>
                    </section>

                    <section className={styles.card}>
                        <div className={styles.cardHeader}>
                            <h2>Account Details</h2>
                            <button className={styles.actionLink}><Download size={14} /> Statement</button>
                        </div>

                        <div className={styles.accountItem}>
                            <div className={styles.accIcon}><CreditCard size={20} /></div>
                            <div className={styles.accInfo}>
                                <p className={styles.accType}>Savings Account</p>
                                <p className={styles.accNum}>{profileData?.account_number}</p>
                                <div className={styles.branchInfo}>
                                    <span>IFSC: {profileData?.ifsc}</span> • <span>Main Branch</span>
                                </div>
                            </div>
                        </div>
                    </section>
                </div>
            </div>
        </div>
    );
};

export default Profile;
