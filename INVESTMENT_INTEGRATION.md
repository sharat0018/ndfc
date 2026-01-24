# NBFC System with Investment Chat Integration

This system now includes both the NBFC loan application system and DHAN AI investment chatbot integrated into a single interface.

## Features Added

### Investment Chatbot Integration
- **DHAN AI Integration**: Full integration with the DHAN AI Flask server
- **Same Interface**: Uses the same chat interface as the loan assistant
- **Live Market Data**: Real-time NSE/BSE stock data, mutual funds, and market news
- **AI Models**: Support for Gemini and Granite AI models
- **Chart Analysis**: Upload stock charts for AI-powered technical analysis
- **Indian Market Focus**: Specialized for Indian stocks, SIPs, and ₹ budgeting

### Navigation
- **Loan Assistant**: Original NBFC loan application chatbot (`/chatbot`)
- **Investment Chat**: New DHAN AI investment assistant (`/investment-chat`)
- **Sidebar Navigation**: Both options available in the sidebar menu

## Quick Start

### Option 1: Automated Startup (Recommended)
```bash
# Run the startup script to start both servers
start_servers.bat
```

### Option 2: Manual Startup
```bash
# Terminal 1 - Start DHAN AI Flask Server
cd "C:\Users\shara\Documents\DHAN AI"
python app.py

# Terminal 2 - Start NBFC FastAPI Server  
cd "C:\Users\shara\Documents\cypher"
python main.py

# Terminal 3 - Start Frontend
cd "C:\Users\shara\Documents\cypher\EY-TECH"
npm run dev
```

## System Architecture

### Backend Services
1. **NBFC FastAPI Server** (Port 8000)
   - Main application server
   - Loan processing and agent orchestration
   - Investment service proxy

2. **DHAN AI Flask Server** (Port 5000)
   - Investment chatbot backend
   - Market data APIs
   - AI model integration (Gemini + Granite)

3. **React Frontend** (Port 5173)
   - Unified user interface
   - Customer authentication
   - Chat interfaces for both services

### API Integration
- **Investment Proxy**: `/api/v1/investment/*` endpoints proxy to DHAN AI server
- **Health Check**: `/api/v1/investment/health` to verify DHAN AI connectivity
- **Chat Endpoint**: `/api/v1/investment/chat` for investment queries
- **Market Data**: `/api/v1/investment/market-data/*` for live market information

## Investment Chat Features

### AI Models
- **Auto Mode**: Intelligent model selection
- **Gemini**: Google's Gemini 2.0 Flash for advanced analysis
- **Granite**: IBM's Granite 3.3 for local processing

### Market Data
- Live NSE/BSE stock prices
- Mutual fund recommendations
- Market sentiment analysis
- Top gainers/losers
- Gold and commodity prices
- IPO information

### User Types
- **General**: Basic investment advice
- **Student**: Educational content and small investment strategies
- **Professional**: Advanced analysis and portfolio management

### Quick Actions
- Trending stocks analysis
- SIP fund recommendations
- Market news updates
- Portfolio suggestions based on income
- Budget planning assistance

## Customer Profiles

The system includes 5 test customer profiles with different financial backgrounds:

1. **Rajesh Kumar** - ₹75K income, 760 credit score
2. **Priya Sharma** - ₹45K income, 720 credit score  
3. **Amit Patel** - ₹120K income, 800 credit score
4. **Sneha Reddy** - ₹25K income, 680 credit score
5. **Vikram Singh** - ₹35K income, 580 credit score

## Configuration

### DHAN AI Configuration
- **Gemini API**: Configured in DHAN AI `.env` file
- **Stock API**: Indian stock market data integration
- **Database**: SQLite for user preferences and watchlists

### NBFC Configuration
- **Firebase**: Customer data and CRM integration
- **PDF Generation**: Loan documents and agreements
- **Session Management**: Cross-service session handling

## Troubleshooting

### Common Issues

1. **DHAN AI Server Not Starting**
   ```bash
   cd "C:\Users\shara\Documents\DHAN AI"
   pip install -r requirements.txt
   python app.py
   ```

2. **Investment Chat Not Working**
   - Check if DHAN AI server is running on port 5000
   - Verify `/api/v1/investment/health` endpoint
   - Check browser console for CORS errors

3. **Market Data Not Loading**
   - Verify DHAN AI server has internet connectivity
   - Check API keys in DHAN AI `.env` file
   - Review DHAN AI server logs for API errors

### Health Checks
- **NBFC System**: `http://localhost:8000/api/v1/health`
- **Investment Service**: `http://localhost:8000/api/v1/investment/health`
- **DHAN AI Direct**: `http://127.0.0.1:5000/`

## Development Notes

### File Structure
```
cypher/
├── app/services/investment_service.py    # Investment proxy service
├── EY-TECH/src/pages/InvestmentChatPage.jsx  # Investment chat UI
├── EY-TECH/src/pages/InvestmentChatPage.module.css  # Investment chat styles
└── start_servers.bat                    # Startup script

DHAN AI/
├── app.py                              # Flask investment server
├── templates/index.html                # DHAN AI web interface
├── utils/                              # AI and stock utilities
└── requirements.txt                    # Python dependencies
```

### API Endpoints
- **Investment Chat**: `POST /api/v1/investment/chat`
- **Chart Analysis**: `POST /api/v1/investment/chart-analysis`
- **Market Data**: `GET /api/v1/investment/market-data/{endpoint}`
- **Health Check**: `GET /api/v1/investment/health`

## Next Steps

1. **Enhanced Integration**: Direct database sharing between services
2. **Unified Authentication**: Single sign-on across both systems
3. **Advanced Analytics**: Investment performance tracking
4. **Mobile App**: React Native version with both loan and investment features
5. **Real-time Notifications**: Market alerts and loan status updates

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review server logs in respective terminal windows
3. Verify all dependencies are installed
4. Ensure both servers are running on correct ports