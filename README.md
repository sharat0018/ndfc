# NBFC Multi-Agent Backend System

A complete, deterministic, multi-agent backend system for a Tata Capital-style NBFC with NO LLM dependencies.

## Features

### Lending Products
- Personal Loan (PL)
- Home Loan (HL)
- Business Loan (BL)
- Vehicle Loan (Used Car / Two-Wheeler)
- Loan Against Property (LAP)
- Loan Against Securities (LAS)

### Multi-Agent Architecture
- **Master Orchestrator**: Routes requests to sector agents
- **Sector Agents**: LENDING, WEALTH, INSURANCE, SERVICE
- **Sales Agents**: Product-specific (PL, HL, BL, Vehicle, LAP, LAS)
- **Functional Agents**:
  - Eligibility Agent
  - Verification Agent (KYC/Docs)
  - Underwriting Agent
  - DSA/Cross-Sell Agent
  - Servicing Agent (TIA-style)
  - Calculator Agent
  - Support/Escalation Agent

### Deterministic Calculators
- EMI Calculator
- Eligibility Calculator
- Balance Transfer Calculator
- Top-Up Calculator
- PMAY Subsidy Calculator
- Area Conversion Calculator
- Stamp Duty Calculator

### Cross-Sell Packages
- Loan Only
- Protection Bundle (Loan + Credit Protection) - 0.25% rate discount
- Wealth Bundle (Loan + SIP) - 0.50% rate discount

### Servicing (TIA-Style)
- Check Eligibility
- Calculate EMI
- Loan Status
- Download Statement
- Repayment Schedule
- Foreclosure Quote
- Raise Grievance

## Installation

```bash
pip install -r requirements.txt
```

## Running the Application

### Backend Only
```bash
python main.py
```
The API will be available at `http://localhost:8000`

### Full Stack (Backend + Frontend)
```bash
# Terminal 1 - Start Backend
python main.py

# Terminal 2 - Start Frontend
cd EY-TECH
npm install
npm run dev
```
Frontend will be available at `http://localhost:5173`

### Using Docker Compose
```bash
docker-compose up
```
- Backend: `http://localhost:8000`
- Frontend: `http://localhost:5173`

## API Documentation

Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Loan Application
```
POST /api/v1/loan/apply
```

Example Personal Loan Request:
```json
{
  "type": "PERSONAL_LOAN",
  "amount": 300000,
  "tenure_months": 36,
  "purpose": "Home renovation",
  "applicant": {
    "customer_id": "CUST001",
    "name": "Rajesh Kumar",
    "age": 32,
    "segment": "SALARIED",
    "monthly_income": 75000,
    "existing_emi": 5000,
    "employment_type": "salaried",
    "job_tenure_months": 48,
    "salary_stable": true,
    "balance_trend": "stable"
  },
  "bureau": {
    "customer_id": "CUST001",
    "credit_score": 760,
    "dpd_months": 0,
    "bounce_count": 0,
    "recent_delinquency": false,
    "pre_approved_limit": 500000
  }
}
```

### Service Request
```
POST /api/v1/service
```

Example Loan Status Request:
```json
{
  "intent_type": "LOAN_STATUS",
  "sector": "LENDING",
  "loan_id": "LOAN001"
}
```

### Calculator
```
POST /api/v1/calculator
```

Example EMI Calculation:
```json
{
  "calculator_type": "EMI",
  "principal": 300000,
  "rate_annual": 12.0,
  "tenure_months": 36
}
```

## Running Tests

```bash
pytest tests/
```

Run specific test file:
```bash
pytest tests/test_pl_flow.py -v
```

## Project Structure

```
/EY-TECH                     # React Frontend (Vite)
  /src
    /components              # React components
    /pages                   # Page components
    /services                # API integration
    /styles                  # CSS styles
  package.json               # Frontend dependencies
  vite.config.js             # Vite configuration
/app
  /core
    orchestrator.py          # Master Orchestrator
    sector_router.py         # Sector routing
    lending_product_router.py# Product routing
    session_service.py       # Session management
    audit_logger.py          # Audit logging
    config_loader.py         # Config loader
  /config
    lending_rules.json       # Credit rules
    offer_mart.json          # Product configs
    cross_sell_rules.json    # Cross-sell rules
    pmay_config.json         # PMAY config
    area_config.json         # Area conversions
    stamp_duty_config.json   # Stamp duty rates
  /models
    common_models.py         # Common domain models
    lending_models.py        # Lending models
    cross_sell_models.py     # Cross-sell models
    service_models.py        # Service models
    calculator_models.py     # Calculator models
  /services
    # Core engines
    emi_engine.py            # EMI calculations
    underwriting_engine.py   # Credit rules
    income_evaluator.py      # Income evaluation
    fraud_checker.py         # Fraud checks
    
    # Sales agents
    pl_sales_agent.py        # Personal Loan
    hl_sales_agent.py        # Home Loan
    bl_sales_agent.py        # Business Loan
    vehicle_sales_agent.py   # Vehicle Loan
    lap_sales_agent.py       # LAP
    las_sales_agent.py       # LAS
    
    # Functional agents
    eligibility_agent.py     # Eligibility
    verification_agent.py    # KYC/Docs
    underwriting_agent.py    # Underwriting
    dsa_cross_sell_agent.py  # Cross-sell
    servicing_agent.py       # Servicing
    calculator_agent.py      # Calculators
    support_escalation_agent.py # Escalation
    
    # Sector agents
    master_agent.py          # Master agent
    lending_sector_agent.py  # Lending sector
    service_sector_agent.py  # Service sector
  /data
    customers.json           # Customer data
    bureau.json              # Bureau data
    accounts.json            # Loan accounts
main.py                      # FastAPI app
```

## Underwriting Rules

### Credit Score
- < 700: REJECT
- 700-740: CONDITIONAL (if FOIR < 40%)
- ≥ 740: APPROVE (if other criteria met)

### FOIR (Fixed Obligation to Income Ratio)
- ≤ 40%: OK
- 40-50%: CONDITIONAL
- ≥ 50%: REJECT

### DPD & Bounces
- DPD ≥ 2 months: REJECT
- Bounces ≥ 2: REJECT
- Recent delinquency: CONDITIONAL or MANUAL_REVIEW

### LTV Limits
- Home Loan: 80% (≤30L), 75% (>30L)
- Vehicle Loan: 80% (Used Car), 85% (Two-Wheeler)
- LAP: 65% (Residential), 55% (Commercial)
- LAS: 50% (MF/Shares), 70% (Bonds)

## Cross-Sell Logic

### Loan Only
- No additional products
- Base rate

### Protection Bundle
- Eligibility: Income ≥ ₹25,000
- Rate discount: 0.25%
- Products: Loan + Credit Protection Insurance

### Wealth Bundle
- Eligibility: Income ≥ ₹50,000
- Rate discount: 0.50%
- Products: Loan + Mutual Fund SIP (₹2,000/month)

## Configuration

All rules are config-driven via JSON files in `/app/config/`:
- `lending_rules.json`: Credit policies
- `offer_mart.json`: Product parameters
- `cross_sell_rules.json`: Cross-sell logic
- `pmay_config.json`: PMAY subsidy rates
- `area_config.json`: Area conversion factors
- `stamp_duty_config.json`: State-wise stamp duty

## Audit Logging

All events are logged to `audit.jsonl` in JSONL format:
- Application creation
- Underwriting decisions
- Agent handoffs
- Service requests

## Tech Stack

- Python 3.x
- FastAPI (REST API)
- Pydantic (Validation)
- pytest (Testing)
- Pure Python (No LLMs)

## Design Principles

1. **Deterministic**: No LLM calls, all logic is rule-based
2. **Config-Driven**: Rules in JSON, easy to modify
3. **Auditable**: Complete audit trail in JSONL
4. **Testable**: Comprehensive test coverage
5. **Modular**: Clean separation of concerns
6. **Extensible**: Easy to add new products/agents

## License

Proprietary - Internal Use Only
