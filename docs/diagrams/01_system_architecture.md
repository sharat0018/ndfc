# System Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        WEB[Web App]
        MOBILE[Mobile App]
        API_CLIENT[API Client]
    end
    
    subgraph "API Gateway"
        FASTAPI[FastAPI Server]
        AUTH[Auth Middleware]
        RATE[Rate Limiter]
        CORS[CORS Middleware]
    end
    
    subgraph "Orchestration Layer"
        MASTER[Master Orchestrator]
        SECTOR[Sector Router]
        PRODUCT[Product Router]
    end
    
    subgraph "Agent Layer"
        subgraph "Sales Agents"
            PL[PL Agent]
            HL[HL Agent]
            BL[BL Agent]
            VL[Vehicle Agent]
            LAP[LAP Agent]
            LAS[LAS Agent]
        end
        
        subgraph "Functional Agents"
            ELIG[Eligibility]
            VERIF[Verification]
            UW[Underwriting]
            CROSS[Cross-Sell]
            CALC[Calculator]
            SERV[Servicing]
            ESC[Escalation]
        end
    end
    
    subgraph "Engine Layer"
        EMI[EMI Engine]
        RISK[Risk Engine]
        FRAUD[Fraud Engine]
        INCOME[Income Evaluator]
    end
    
    subgraph "Service Layer"
        CONSENT[Consent Service]
        DOC[Document Service]
        PII[PII Masking]
        ENC[Encryption]
        NOTIF[Notification]
    end
    
    subgraph "Data Layer"
        FIREBASE[(Firebase)]
        CACHE[(Redis Cache)]
    end
    
    subgraph "Observability"
        LOGS[Multi-Level Logs]
        METRICS[Metrics Collector]
        TRACE[Distributed Tracer]
    end
    
    WEB --> FASTAPI
    MOBILE --> FASTAPI
    API_CLIENT --> FASTAPI
    
    FASTAPI --> AUTH
    AUTH --> RATE
    RATE --> CORS
    CORS --> MASTER
    
    MASTER --> SECTOR
    SECTOR --> PRODUCT
    PRODUCT --> PL
    PRODUCT --> HL
    PRODUCT --> BL
    
    PL --> ELIG
    ELIG --> VERIF
    VERIF --> UW
    UW --> CROSS
    
    UW --> RISK
    UW --> FRAUD
    RISK --> EMI
    
    VERIF --> DOC
    MASTER --> CONSENT
    
    ELIG --> FIREBASE
    UW --> FIREBASE
    DOC --> FIREBASE
    CONSENT --> FIREBASE
    
    MASTER --> LOGS
    MASTER --> METRICS
    MASTER --> TRACE
```
