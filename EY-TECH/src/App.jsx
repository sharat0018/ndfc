import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/CustomerAuth';
import CustomerLogin from './components/auth/CustomerLogin';
import Layout from './components/layout/Layout';
import Dashboard from './pages/Dashboard';
import Loans from './pages/Loans';
import Investments from './pages/Investments';
import Transactions from './pages/Transactions';
import Notifications from './pages/Notifications';
import Profile from './pages/Profile';
import Settings from './pages/Settings';
import ChatbotPage from './pages/ChatbotPage';
import InvestmentChatPage from './pages/InvestmentChatPage';

function AppContent() {
    const { currentUser, logout } = useAuth();

    if (!currentUser) {
        return <CustomerLogin />;
    }

    return (
        <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
            <Routes>
                <Route path="/" element={<Layout currentUser={currentUser} onLogout={logout} />}>
                    <Route index element={<Dashboard currentUser={currentUser} />} />
                    <Route path="loans" element={<Loans currentUser={currentUser} />} />
                    <Route path="investments" element={<Investments currentUser={currentUser} />} />
                    <Route path="transactions" element={<Transactions currentUser={currentUser} />} />
                    <Route path="notifications" element={<Notifications currentUser={currentUser} />} />
                    <Route path="profile" element={<Profile currentUser={currentUser} />} />
                    <Route path="settings" element={<Settings currentUser={currentUser} onLogout={logout} />} />
                    <Route path="chatbot" element={<ChatbotPage currentUser={currentUser} />} />
                    <Route path="investment-chat" element={<InvestmentChatPage />} />
                </Route>
            </Routes>
        </Router>
    );
}

function App() {
    return (
        <AuthProvider>
            <AppContent />
        </AuthProvider>
    );
}

export default App;