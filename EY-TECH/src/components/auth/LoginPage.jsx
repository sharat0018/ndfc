import React, { useState } from 'react';
import './LoginPage.css';

const LoginPage = ({ onLogin }) => {
  const [credentials, setCredentials] = useState({
    username: '',
    password: ''
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  // 33 Customer profiles for testing different scenarios
  const customerProfiles = {
    'user1': {
      name: 'Rajesh Kumar (Excellent)',
      income: 75000,
      credit_score: 780,
      segment: 'SALARIED',
      customer_id: 'CUST001',
      scenario: 'High Income, Excellent Credit'
    },
    'user2': {
      name: 'Priya Sharma (Good)',
      income: 45000,
      credit_score: 720,
      segment: 'SALARIED',
      customer_id: 'CUST002',
      scenario: 'Medium Income, Good Credit'
    },
    'user3': {
      name: 'Amit Patel (Fair)',
      income: 35000,
      credit_score: 680,
      segment: 'SALARIED',
      customer_id: 'CUST003',
      scenario: 'Lower Income, Fair Credit'
    },
    'user4': {
      name: 'Sunita Reddy (Premium)',
      income: 120000,
      credit_score: 800,
      segment: 'SALARIED',
      customer_id: 'CUST004',
      scenario: 'Very High Income, Premium Credit'
    },
    'user5': {
      name: 'Vikram Singh (Average)',
      income: 50000,
      credit_score: 650,
      segment: 'SALARIED',
      customer_id: 'CUST005',
      scenario: 'Average Income, Average Credit'
    },
    'user6': {
      name: 'Deepika Joshi (New)',
      income: 40000,
      credit_score: 600,
      segment: 'SALARIED',
      customer_id: 'CUST006',
      scenario: 'New to Credit, Building Score'
    },
    'user7': {
      name: 'Ravi Kumar (Self-Employed)',
      income: 80000,
      credit_score: 740,
      segment: 'SELF_EMPLOYED',
      customer_id: 'CUST007',
      scenario: 'Self-Employed, Good Credit'
    },
    'user8': {
      name: 'Meera Gupta (Professional)',
      income: 95000,
      credit_score: 760,
      segment: 'PROFESSIONAL',
      customer_id: 'CUST008',
      scenario: 'Professional, High Income'
    },
    'user9': {
      name: 'Arjun Nair (Young)',
      income: 30000,
      credit_score: 620,
      segment: 'SALARIED',
      customer_id: 'CUST009',
      scenario: 'Young Professional, Entry Level'
    },
    'user10': {
      name: 'Kavita Desai (Senior)',
      income: 85000,
      credit_score: 790,
      segment: 'SALARIED',
      customer_id: 'CUST010',
      scenario: 'Senior Professional, Excellent'
    },
    'user11': {
      name: 'Rohit Agarwal (Business)',
      income: 150000,
      credit_score: 750,
      segment: 'BUSINESS',
      customer_id: 'CUST011',
      scenario: 'Business Owner, High Income'
    },
    'user12': {
      name: 'Anjali Mehta (Consultant)',
      income: 65000,
      credit_score: 710,
      segment: 'CONSULTANT',
      customer_id: 'CUST012',
      scenario: 'Consultant, Good Profile'
    },
    'user13': {
      name: 'Suresh Pillai (Retired)',
      income: 25000,
      credit_score: 700,
      segment: 'PENSIONER',
      customer_id: 'CUST013',
      scenario: 'Retired, Pension Income'
    },
    'user14': {
      name: 'Neha Kapoor (Freelancer)',
      income: 55000,
      credit_score: 690,
      segment: 'FREELANCER',
      customer_id: 'CUST014',
      scenario: 'Freelancer, Variable Income'
    },
    'user15': {
      name: 'Manoj Tiwari (Government)',
      income: 60000,
      credit_score: 730,
      segment: 'GOVERNMENT',
      customer_id: 'CUST015',
      scenario: 'Government Employee, Stable'
    },
    'user16': {
      name: 'Pooja Bansal (Doctor)',
      income: 180000,
      credit_score: 780,
      segment: 'DOCTOR',
      customer_id: 'CUST016',
      scenario: 'Medical Professional, Premium'
    },
    'user17': {
      name: 'Kiran Rao (Engineer)',
      income: 90000,
      credit_score: 750,
      segment: 'ENGINEER',
      customer_id: 'CUST017',
      scenario: 'Software Engineer, Tech Sector'
    },
    'user18': {
      name: 'Sanjay Verma (Sales)',
      income: 70000,
      credit_score: 720,
      segment: 'SALES',
      customer_id: 'CUST018',
      scenario: 'Sales Professional, Incentive Based'
    },
    'user19': {
      name: 'Rekha Iyer (Teacher)',
      income: 45000,
      credit_score: 710,
      segment: 'TEACHER',
      customer_id: 'CUST019',
      scenario: 'Education Sector, Stable Income'
    },
    'user20': {
      name: 'Ashok Jain (Trader)',
      income: 100000,
      credit_score: 680,
      segment: 'TRADER',
      customer_id: 'CUST020',
      scenario: 'Stock Trader, High Risk Profile'
    },
    'user21': {
      name: 'Geeta Sharma (Housewife)',
      income: 20000,
      credit_score: 650,
      segment: 'HOUSEWIFE',
      customer_id: 'CUST021',
      scenario: 'Homemaker, Spouse Income'
    },
    'user22': {
      name: 'Rahul Khanna (Startup)',
      income: 40000,
      credit_score: 660,
      segment: 'STARTUP',
      customer_id: 'CUST022',
      scenario: 'Startup Employee, Growth Stage'
    },
    'user23': {
      name: 'Shweta Malhotra (CA)',
      income: 110000,
      credit_score: 770,
      segment: 'CA',
      customer_id: 'CUST023',
      scenario: 'Chartered Accountant, Professional'
    },
    'user24': {
      name: 'Dinesh Kumar (Farmer)',
      income: 35000,
      credit_score: 640,
      segment: 'FARMER',
      customer_id: 'CUST024',
      scenario: 'Agricultural Income, Seasonal'
    },
    'user25': {
      name: 'Lakshmi Nair (Nurse)',
      income: 50000,
      credit_score: 720,
      segment: 'NURSE',
      customer_id: 'CUST025',
      scenario: 'Healthcare Worker, Essential'
    },
    'user26': {
      name: 'Harish Gupta (Banker)',
      income: 85000,
      credit_score: 780,
      segment: 'BANKER',
      customer_id: 'CUST026',
      scenario: 'Banking Professional, Financial'
    },
    'user27': {
      name: 'Nisha Agarwal (Lawyer)',
      income: 130000,
      credit_score: 760,
      segment: 'LAWYER',
      customer_id: 'CUST027',
      scenario: 'Legal Professional, High Income'
    },
    'user28': {
      name: 'Rajiv Saxena (Pilot)',
      income: 200000,
      credit_score: 790,
      segment: 'PILOT',
      customer_id: 'CUST028',
      scenario: 'Aviation Professional, Premium'
    },
    'user29': {
      name: 'Seema Joshi (Artist)',
      income: 25000,
      credit_score: 610,
      segment: 'ARTIST',
      customer_id: 'CUST029',
      scenario: 'Creative Professional, Irregular'
    },
    'user30': {
      name: 'Anil Chopra (Contractor)',
      income: 75000,
      credit_score: 700,
      segment: 'CONTRACTOR',
      customer_id: 'CUST030',
      scenario: 'Construction Contractor, Project'
    },
    'user31': {
      name: 'Vandana Singh (HR)',
      income: 65000,
      credit_score: 740,
      segment: 'HR',
      customer_id: 'CUST031',
      scenario: 'Human Resources, Corporate'
    },
    'user32': {
      name: 'Mohan Das (Driver)',
      income: 28000,
      credit_score: 580,
      segment: 'DRIVER',
      customer_id: 'CUST032',
      scenario: 'Professional Driver, Service'
    },
    'user33': {
      name: 'Radha Krishnan (Scientist)',
      income: 95000,
      credit_score: 770,
      segment: 'SCIENTIST',
      customer_id: 'CUST033',
      scenario: 'Research Scientist, Government'
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    // Validate credentials
    const validUsers = Object.keys(customerProfiles);
    const expectedPassword = 'user@123';

    if (!validUsers.includes(credentials.username)) {
      setError('Invalid username. Please use user1 to user33.');
      setLoading(false);
      return;
    }

    if (credentials.password !== expectedPassword) {
      setError('Invalid password. Please use user@123');
      setLoading(false);
      return;
    }

    // Simulate login delay
    setTimeout(() => {
      const userProfile = customerProfiles[credentials.username];
      onLogin(userProfile);
      setLoading(false);
    }, 1000);
  };

  const handleQuickLogin = (username) => {
    setCredentials({
      username: username,
      password: 'user@123'
    });
  };

  return (
    <div className="login-container">
      <div className="login-background">
        <div className="login-card">
          <div className="login-header">
            <div className="logo-section">
              <div className="logo-icon">🏦</div>
              <h1>NBFC Assistant</h1>
              <p>Multi-Agent Banking System</p>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="login-form">
            <div className="form-group">
              <label htmlFor="username">Username</label>
              <input
                type="text"
                id="username"
                value={credentials.username}
                onChange={(e) => setCredentials({...credentials, username: e.target.value})}
                placeholder="Enter username (user1 to user33)"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="password">Password</label>
              <input
                type="password"
                id="password"
                value={credentials.password}
                onChange={(e) => setCredentials({...credentials, password: e.target.value})}
                placeholder="Enter password"
                required
              />
            </div>

            {error && <div className="error-message">{error}</div>}

            <button type="submit" className="login-button" disabled={loading}>
              {loading ? 'Logging in...' : 'Login'}
            </button>
          </form>

          <div className="quick-login-section">
            <h3>Quick Login - Test Profiles</h3>
            <div className="profile-grid">
              {Object.entries(customerProfiles).slice(0, 6).map(([username, profile]) => (
                <div 
                  key={username} 
                  className="profile-card"
                  onClick={() => handleQuickLogin(username)}
                >
                  <div className="profile-name">{profile.name}</div>
                  <div className="profile-details">
                    <span className="income">₹{profile.income.toLocaleString()}/mo</span>
                    <span className="credit-score">Score: {profile.credit_score}</span>
                  </div>
                  <div className="profile-scenario">{profile.scenario}</div>
                  <div className="username-hint">({username})</div>
                </div>
              ))}
            </div>
            <div className="more-profiles">
              <p>+ 27 more profiles available (user7 to user33)</p>
              <p className="login-hint">All passwords: <strong>user@123</strong></p>
            </div>
          </div>

          <div className="login-footer">
            <p>© 2024 NBFC Multi-Agent System</p>
            <p>Secure • Intelligent • Multilingual</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;