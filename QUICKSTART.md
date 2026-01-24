# Quick Start Guide

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Run the Application

### Option 1: Run FastAPI Server
```bash
python main.py
```

Access the API at `http://localhost:8000`

### Option 2: Run Sample Demo
```bash
python run_sample.py
```

This will demonstrate all features with sample data.

## Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_pl_flow.py -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

## Quick API Examples

### 1. Apply for Personal Loan

```bash
curl -X POST http://localhost:8000/api/v1/loan/apply \
  -H "Content-Type: application/json" \
  -d '{
    "type": "PERSONAL_LOAN",
    "amount": 300000,
    "tenure_months": 36,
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
  }'
```

### 2. Calculate EMI

```bash
curl -X POST http://localhost:8000/api/v1/calculator \
  -H "Content-Type: application/json" \
  -d '{
    "calculator_type": "EMI",
    "principal": 300000,
    "rate_annual": 12.0,
    "tenure_months": 36
  }'
```

### 3. Check Loan Status

```bash
curl -X POST http://localhost:8000/api/v1/service \
  -H "Content-Type: application/json" \
  -d '{
    "intent_type": "LOAN_STATUS",
    "sector": "LENDING",
    "loan_id": "LOAN001"
  }'
```

### 4. Calculate PMAY Subsidy

```bash
curl -X POST http://localhost:8000/api/v1/calculator \
  -H "Content-Type: application/json" \
  -d '{
    "calculator_type": "PMAY",
    "principal": 800000,
    "extra": {"income_category": "MIG1"}
  }'
```

### 5. Calculate Stamp Duty

```bash
curl -X POST http://localhost:8000/api/v1/calculator \
  -H "Content-Type: application/json" \
  -d '{
    "calculator_type": "STAMP_DUTY",
    "property_value": 5000000,
    "state": "Maharashtra"
  }'
```

## Supported Loan Products

1. **Personal Loan** - Quick unsecured loans
2. **Home Loan** - Property purchase/construction
3. **Business Loan** - Working capital/expansion
4. **Vehicle Loan** - Used car/two-wheeler
5. **Loan Against Property** - Secured against property
6. **Loan Against Securities** - Against MF/shares/bonds

## Key Features

✓ **Deterministic** - No LLM, pure rule-based logic
✓ **Multi-Agent** - Master orchestrator + specialized agents
✓ **Cross-Sell** - Smart package recommendations
✓ **Calculators** - EMI, Eligibility, PMAY, Stamp Duty, etc.
✓ **Servicing** - TIA-style self-service
✓ **Auditable** - Complete JSONL audit trail
✓ **Testable** - Comprehensive test coverage

## Architecture

```
Request → Master Agent → Sector Router → Product Router
                              ↓
                    Lending Sector Agent
                              ↓
        ┌─────────────────────┼─────────────────────┐
        ↓                     ↓                     ↓
   Sales Agent        Eligibility Agent    Verification Agent
        ↓                     ↓                     ↓
   Underwriting Agent → Cross-Sell Agent → Sanction Service
```

## Configuration

All rules are in `/app/config/`:
- `lending_rules.json` - Credit policies
- `offer_mart.json` - Product parameters
- `cross_sell_rules.json` - Package logic
- `pmay_config.json` - PMAY subsidy
- `area_config.json` - Area conversions
- `stamp_duty_config.json` - Stamp duty rates

## Troubleshooting

### Import Errors
Make sure you're in the project root directory:
```bash
cd c:\Users\shara\Documents\cypher
```

### Port Already in Use
Change the port in `main.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8001)
```

### Test Failures
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

## Next Steps

1. Explore the API documentation at `http://localhost:8000/docs`
2. Review test files in `/tests/` for more examples
3. Modify configs in `/app/config/` to customize rules
4. Check `audit.jsonl` for complete audit trail

## Support

For issues or questions, refer to:
- README.md - Complete documentation
- /tests/ - Test examples
- /app/config/ - Configuration files
