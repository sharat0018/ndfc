# Compliance Data Flow Diagram

```mermaid
flowchart LR
    subgraph "Consent Management"
        REQ[Request] --> CHECK_CONSENT{Consent<br/>Status?}
        CHECK_CONSENT -->|Not Asked| ASK[Request Consent]
        CHECK_CONSENT -->|Pending| WAIT[Wait for Response]
        CHECK_CONSENT -->|Denied| STOP[Stop Processing]
        CHECK_CONSENT -->|Granted| PROCEED[Proceed]
        ASK --> STORE_CONSENT[(Store Consent)]
    end
    
    subgraph "KYC & Bureau"
        PROCEED --> KYC[KYC Check]
        KYC --> PII_MASK[Mask PII]
        PII_MASK --> BUREAU[Bureau Pull]
        BUREAU --> ENCRYPT[Encrypt Sensitive Data]
    end
    
    subgraph "Underwriting"
        ENCRYPT --> UW[Underwriting]
        UW --> RISK[Risk Scoring]
        RISK --> FRAUD[Fraud Detection]
        FRAUD --> DECISION{Decision}
    end
    
    subgraph "Approval & KFS"
        DECISION -->|Approve| KFS[Generate KFS]
        KFS --> PRICING[Pricing Transparency]
        PRICING --> SANCTION[Sanction Letter]
        SANCTION --> COOLING[Cooling-off Period]
    end
    
    subgraph "Cross-Sell Compliance"
        COOLING --> CROSS_SELL{Cross-Sell<br/>Offered?}
        CROSS_SELL -->|Yes| NO_FORCE[No Forced Bundling]
        NO_FORCE --> TRANSPARENT[Transparent Pricing]
        CROSS_SELL -->|No| LOAN_ONLY[Loan Only]
    end
    
    subgraph "Audit & Data Localization"
        TRANSPARENT --> AUDIT[Audit Log]
        LOAN_ONLY --> AUDIT
        AUDIT --> MASK_AUDIT[Mask PII in Logs]
        MASK_AUDIT --> LOCAL_STORE[(Data Localization<br/>India)]
    end
    
    DECISION -->|Reject| AUDIT
    DECISION -->|Manual Review| AUDIT
    
    STOP --> AUDIT
```
