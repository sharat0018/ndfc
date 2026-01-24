import React, { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, BarChart, Bar, XAxis, YAxis } from 'recharts';
import DataService from '../../services/dataService.js';
import styles from './ExpenditureChart.module.css';

const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
        const data = payload[0].payload || payload[0];
        return (
            <div style={{
                backgroundColor: 'var(--color-bg-card)',
                padding: '8px 12px',
                border: '1px solid var(--color-border)',
                borderRadius: '8px',
                boxShadow: 'var(--shadow-md)'
            }}>
                <p style={{
                    color: 'var(--color-text-main)',
                    margin: 0,
                    fontSize: '0.9rem',
                    fontWeight: 500
                }}>
                    {data.name || label}: <span style={{ fontWeight: 600 }}>₹{data.value}</span>
                </p>
            </div>
        );
    }
    return null;
};

const ExpenditureChart = ({ currentUser }) => {
    const [chartType, setChartType] = useState('pie'); // 'pie' or 'bar'
    const [timeRange, setTimeRange] = useState('month');

    const [data, setData] = useState([
        { name: 'Food', value: 400, color: '#6366f1' },
        { name: 'Transport', value: 300, color: '#f43f5e' },
        { name: 'Shopping', value: 300, color: '#eab308' },
        { name: 'Bills', value: 200, color: '#22c55e' },
        { name: 'EMI', value: 500, color: '#a855f7' },
    ]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchExpenditureData = async () => {
            try {
                const response = await DataService.serviceRequest({
                    intent_type: 'EXPENDITURE_ANALYSIS',
                    sector: 'SERVICE',
                    customer_id: currentUser?.customer_id,
                    time_range: timeRange,
                    channel: 'WEB'
                });
                if (response && response.expenditure_data) {
                    setData(response.expenditure_data);
                } else {
                    // Generate user-specific expenditure data
                    const monthlyIncome = currentUser?.monthly_income || 50000;
                    const foodExp = Math.floor(monthlyIncome * 0.15);
                    const transportExp = Math.floor(monthlyIncome * 0.08);
                    const shoppingExp = Math.floor(monthlyIncome * 0.12);
                    const billsExp = Math.floor(monthlyIncome * 0.10);
                    const emiExp = Math.floor(monthlyIncome * 0.25);
                    
                    setData([
                        { name: 'Food', value: foodExp, color: '#6366f1' },
                        { name: 'Transport', value: transportExp, color: '#f43f5e' },
                        { name: 'Shopping', value: shoppingExp, color: '#eab308' },
                        { name: 'Bills', value: billsExp, color: '#22c55e' },
                        { name: 'EMI', value: emiExp, color: '#a855f7' },
                    ]);
                }
            } catch (error) {
                console.error('Failed to fetch expenditure data:', error);
                // Generate user-specific expenditure data on error
                const monthlyIncome = currentUser?.monthly_income || 50000;
                const foodExp = Math.floor(monthlyIncome * 0.15);
                const transportExp = Math.floor(monthlyIncome * 0.08);
                const shoppingExp = Math.floor(monthlyIncome * 0.12);
                const billsExp = Math.floor(monthlyIncome * 0.10);
                const emiExp = Math.floor(monthlyIncome * 0.25);
                
                setData([
                    { name: 'Food', value: foodExp, color: '#6366f1' },
                    { name: 'Transport', value: transportExp, color: '#f43f5e' },
                    { name: 'Shopping', value: shoppingExp, color: '#eab308' },
                    { name: 'Bills', value: billsExp, color: '#22c55e' },
                    { name: 'EMI', value: emiExp, color: '#a855f7' },
                ]);
            } finally {
                setLoading(false);
            }
        };
        fetchExpenditureData();
    }, [timeRange]);

    return (
        <div className={styles.container}>
            <div className={styles.header}>
                <h3>Expenditure</h3>
                <div className={styles.controls}>
                    <select
                        value={timeRange}
                        onChange={(e) => setTimeRange(e.target.value)}
                        className={styles.select}
                    >
                        <option value="week">This Week</option>
                        <option value="month">This Month</option>
                        <option value="quarter">Last 3 Months</option>
                    </select>
                    <div className={styles.toggles}>
                        <button
                            className={`${styles.toggleBtn} ${chartType === 'pie' ? styles.active : ''}`}
                            onClick={() => setChartType('pie')}
                        >
                            Pie
                        </button>
                        <button
                            className={`${styles.toggleBtn} ${chartType === 'bar' ? styles.active : ''}`}
                            onClick={() => setChartType('bar')}
                        >
                            Bar
                        </button>
                    </div>
                </div>
            </div>

            <div className={styles.chartArea}>
                <ResponsiveContainer width="100%" height="100%">
                    {chartType === 'pie' ? (
                        <PieChart>
                            <Pie
                                data={data}
                                cx="50%"
                                cy="50%"
                                innerRadius={60}
                                outerRadius={80}
                                paddingAngle={5}
                                dataKey="value"
                            >
                                {data.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={entry.color} />
                                ))}
                            </Pie>
                            <Tooltip content={<CustomTooltip />} />
                        </PieChart>
                    ) : (
                        <BarChart data={data}>
                            <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fontSize: 12 }} />
                            <YAxis hide />
                            <Tooltip cursor={{ fill: 'transparent' }} content={<CustomTooltip />} />
                            <Bar dataKey="value" radius={[4, 4, 0, 0]}>
                                {data.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={entry.color} />
                                ))}
                            </Bar>
                        </BarChart>
                    )}
                </ResponsiveContainer>
            </div>

            <div className={styles.legend}>
                {data.map((item) => (
                    <div key={item.name} className={styles.legendItem}>
                        <div className={styles.dot} style={{ backgroundColor: item.color }} />
                        <span className={styles.legendLabel}>{item.name}</span>
                        <span className={styles.legendValue}>₹{item.value.toLocaleString()}</span>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default ExpenditureChart;
