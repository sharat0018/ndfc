# Loan Approval Sequence Diagram

```mermaid
sequenceDiagram
    participant C as Customer
    participant API as FastAPI
    participant M as Master Orchestrator
    participant CS as Consent Service
    participant SA as Sales Agent
    participant EA as Eligibility Agent
    participant VA as Verification Agent
    participant UA as Underwriting Agent
    participant RE as Risk Engine
    participant XS as Cross-Sell Agent
    participant DB as Firebase
    participant AL as Audit Logger
    
    C->>API: POST /api/v1/loan/apply
    API->>M: Process Request
    M->>CS: Check Consent
    
    alt Consent Not Granted
        CS-->>M: Consent Required
        M-->>API: 403 Consent Required
        API-->>C: Consent Required Response
    else Consent Granted
        CS-->>M: Consent OK
        M->>SA: Route to Sales Agent
        SA->>SA: Normalize Application
        SA->>SA: Compute Offers
        SA->>EA: Check Eligibility
        EA->>EA: Calculate Max Amount
        EA->>EA: Check FOIR
        
        alt Not Eligible
            EA-->>SA: Not Eligible
            SA-->>M: Rejected
            M->>AL: Log Rejection
            AL->>DB: Store Audit Event
            M-->>API: Rejection Response
            API-->>C: Application Rejected
        else Eligible
            EA-->>SA: Eligible
            SA->>VA: Verify KYC
            VA->>DB: Check KYC Status
            DB-->>VA: KYC Data
            
            alt KYC Incomplete
                VA-->>SA: KYC Pending
                SA-->>M: Pending KYC
                M-->>API: KYC Pending Response
                API-->>C: Complete KYC
            else KYC Complete
                VA-->>SA: KYC Verified
                SA->>UA: Underwrite
                UA->>RE: Calculate Risk Score
                RE-->>UA: Risk Score
                UA->>UA: Apply Credit Rules
                
                alt Rejected
                    UA-->>SA: Rejected
                    SA-->>M: Rejected
                    M->>AL: Log Rejection
                    AL->>DB: Store Audit Event
                    M-->>API: Rejection Response
                    API-->>C: Application Rejected
                else Approved
                    UA-->>SA: Approved
                    SA->>XS: Generate Packages
                    XS-->>SA: Cross-Sell Packages
                    SA->>SA: Generate Sanction + KFS
                    SA-->>M: Approval with Packages
                    M->>AL: Log Approval
                    AL->>DB: Store Audit Event
                    M->>DB: Store Loan Application
                    M-->>API: Approval Response
                    API-->>C: Application Approved
                end
            end
        end
    end
```
