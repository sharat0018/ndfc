# EY-TECH Banking Frontend

React-based frontend for the NBFC Multi-Agent Banking System.

## Features

- **Dashboard**: Account summary, credit cards, expenditure charts
- **Loans**: Active loans, EMI calculator, loan applications
- **Investments**: Mutual funds, insurance, other products
- **Transactions**: Transaction history and management
- **Chatbot**: AI-powered banking assistant
- **Mobile Responsive**: Optimized for all device sizes

## Tech Stack

- React 18
- Vite (Build tool)
- React Router DOM
- Framer Motion (Animations)
- Lucide React (Icons)
- Recharts (Charts)

## Setup Instructions

### Prerequisites
- Node.js 18+ 
- npm or yarn

### Installation

1. **Install dependencies**:
   ```bash
   npm install
   ```

2. **Environment Setup**:
   - Copy `.env.example` to `.env`
   - Update environment variables if needed

3. **Start Development Server**:
   ```bash
   npm run dev
   ```
   
   The app will be available at `http://localhost:5173`

### Backend Connection

The frontend is configured to connect to the NBFC Multi-Agent Backend:
- **Backend URL**: `http://localhost:8000`
- **API Proxy**: Configured in `vite.config.js`
- **CORS**: Backend allows `localhost:5173`

### Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

### API Integration

The frontend connects to these backend endpoints:
- `POST /api/v1/loan/apply` - Loan applications
- `POST /api/v1/calculator` - EMI and other calculations
- `POST /api/v1/service` - Service requests
- `POST /api/v1/consent` - Consent management
- `POST /api/v1/document/upload` - Document uploads

### Project Structure

```
src/
├── components/
│   ├── chatbot/          # Chatbot components
│   ├── dashboard/        # Dashboard widgets
│   ├── investments/      # Investment components
│   ├── layout/           # Layout components
│   └── loans/            # Loan components
├── context/              # React contexts
├── pages/                # Page components
├── services/             # API services
├── styles/               # Global styles
├── App.jsx               # Main app component
└── main.jsx              # Entry point
```

### Docker Support

Build and run with Docker:
```bash
docker build -t ey-tech-frontend .
docker run -p 5173:5173 ey-tech-frontend
```

Or use docker-compose from the root directory:
```bash
docker-compose up ey-tech-frontend
```

## Integration with NBFC Backend

This frontend is designed to work with the NBFC Multi-Agent Backend System:

1. **Loan Applications**: Full loan application flow with 6 product types
2. **Calculators**: EMI, eligibility, and other financial calculators  
3. **Service Requests**: Loan status, statements, grievances
4. **Document Management**: Upload and verification
5. **Chatbot Integration**: AI-powered banking assistant
6. **Real-time Updates**: Live loan status and notifications

## Development Notes

- Uses Vite for fast development and building
- Configured with proxy for seamless API integration
- Mobile-first responsive design
- Component-based architecture with CSS modules
- Environment-based configuration