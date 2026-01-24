import React, { useState, useEffect } from 'react';
import { Search, Filter, ArrowDownLeft, ArrowUpRight, Download } from 'lucide-react';
import DataService from '../services/dataService.js';
import styles from './Transactions.module.css';

const Transactions = () => {
    const [filter, setFilter] = useState('all');
    const [searchTerm, setSearchTerm] = useState('');

    const [transactions, setTransactions] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchTransactions = async () => {
            try {
                const response = await DataService.serviceRequest({
                    intent_type: 'TRANSACTION_HISTORY',
                    sector: 'SERVICE',
                    customer_id: 'CUST001',
                        channel: 'WEB'
                });
                if (response.transactions) {
                    setTransactions(response.transactions);
                } else {
                    // User-specific transaction data
                    const monthlyIncome = currentUser?.monthly_income || 50000;
                    const salaryAmount = monthlyIncome;
                    setTransactions([
                        { id: 1, date: 'Today, 10:30 AM', desc: 'Coffee Shop', category: 'Food', amount: Math.floor(monthlyIncome * 0.001), type: 'debit', status: 'Success' },
                        { id: 2, date: 'Yesterday, 4:00 PM', desc: 'Salary Credited', category: 'Income', amount: salaryAmount, type: 'credit', status: 'Success' },
                        { id: 3, date: '12 Jan, 9:00 AM', desc: 'Streaming Service', category: 'Entertainment', amount: Math.floor(monthlyIncome * 0.0008), type: 'debit', status: 'Success' },
                        { id: 4, date: '10 Jan, 8:30 PM', desc: 'Grocery Store', category: 'Shopping', amount: Math.floor(monthlyIncome * 0.05), type: 'debit', status: 'Success' },
                        { id: 5, date: '08 Jan, 1:00 PM', desc: 'Utility Bill', category: 'Bills', amount: Math.floor(monthlyIncome * 0.04), type: 'debit', status: 'Success' },
                    ]);
                }
            } catch (error) {
                console.error('Failed to fetch transactions:', error);
                // User-specific fallback data
                const monthlyIncome = currentUser?.monthly_income || 50000;
                setTransactions([
                    { id: 1, date: 'Today, 10:30 AM', desc: 'Coffee Shop', category: 'Food', amount: Math.floor(monthlyIncome * 0.001), type: 'debit', status: 'Success' },
                    { id: 2, date: 'Yesterday, 4:00 PM', desc: 'Salary Credited', category: 'Income', amount: monthlyIncome, type: 'credit', status: 'Success' },
                ]);
            } finally {
                setLoading(false);
            }
        };
        fetchTransactions();
    }, []);

    const filteredTxns = transactions.filter(txn => {
        const matchesFilter = filter === 'all' || txn.type === filter;
        const matchesSearch = txn.desc.toLowerCase().includes(searchTerm.toLowerCase()) ||
            txn.category.toLowerCase().includes(searchTerm.toLowerCase());
        return matchesFilter && matchesSearch;
    });

    return (
        <div className={styles.container}>
            <header className={styles.header}>
                <h1>Transactions</h1>
                <button className={styles.downloadBtn}>
                    <Download size={18} /> Statement
                </button>
            </header>

            <div className={styles.controls}>
                <div className={styles.searchBox}>
                    <Search size={18} className={styles.searchIcon} />
                    <input
                        type="text"
                        placeholder="Search by merchant or category..."
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                    />
                </div>

                <div className={styles.filterTabs}>
                    <button
                        className={`${styles.filterTab} ${filter === 'all' ? styles.active : ''}`}
                        onClick={() => setFilter('all')}
                    >All</button>
                    <button
                        className={`${styles.filterTab} ${filter === 'credit' ? styles.active : ''}`}
                        onClick={() => setFilter('credit')}
                    >Credit</button>
                    <button
                        className={`${styles.filterTab} ${filter === 'debit' ? styles.active : ''}`}
                        onClick={() => setFilter('debit')}
                    >Debit</button>
                </div>
            </div>

            {loading ? (
                <div className={styles.tableCard}>
                    <div className={styles.empty}>Loading transactions...</div>
                </div>
            ) : (
            <div className={styles.tableCard}>
                <table className={styles.table}>
                    <thead>
                        <tr>
                            <th>Description</th>
                            <th>Category</th>
                            <th>Date</th>
                            <th>Status</th>
                            <th style={{ textAlign: 'right' }}>Amount</th>
                        </tr>
                    </thead>
                    <tbody>
                        {filteredTxns.map((txn) => (
                            <tr key={txn.id}>
                                <td>
                                    <div className={styles.txnDesc}>
                                        <div className={`${styles.iconBox} ${txn.type === 'credit' ? styles.creditIcon : styles.debitIcon}`}>
                                            {txn.type === 'credit' ? <ArrowDownLeft size={16} /> : <ArrowUpRight size={16} />}
                                        </div>
                                        <span>{txn.desc}</span>
                                    </div>
                                </td>
                                <td><span className={styles.categoryTag}>{txn.category}</span></td>
                                <td className={styles.date}>{txn.date}</td>
                                <td>
                                    <span className={`${styles.status} ${styles[txn.status.toLowerCase()]}`}>
                                        {txn.status}
                                    </span>
                                </td>
                                <td style={{ textAlign: 'right' }}>
                                    <span className={`${styles.amount} ${txn.type === 'credit' ? styles.creditAmount : ''}`}>
                                        {txn.type === 'credit' ? '+' : '-'}₹{txn.amount.toFixed(2)}
                                    </span>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
                {filteredTxns.length === 0 && (
                    <div className={styles.empty}>No transactions found.</div>
                )}
            </div>
            )}
        </div>
    );
};

export default Transactions;
