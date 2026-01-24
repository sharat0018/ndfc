import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import { PrivacyProvider } from './context/PrivacyContext.jsx'
import { ThemeProvider } from './context/ThemeContext.jsx'
import './styles/main.css'
import './styles/variables.css'

import ErrorBoundary from './components/ErrorBoundary.jsx'

ReactDOM.createRoot(document.getElementById('root')).render(
    <React.StrictMode>
        <ErrorBoundary>
            <ThemeProvider>
                <PrivacyProvider>
                    <App />
                </PrivacyProvider>
            </ThemeProvider>
        </ErrorBoundary>
    </React.StrictMode>,
)
