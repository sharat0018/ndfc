# Firebase Database Schema (ER Diagram)

```mermaid
erDiagram
    CUSTOMERS ||--o{ LOANS : applies
    CUSTOMERS ||--o{ CONSENTS : gives
    CUSTOMERS ||--o{ AUDIT_EVENTS : generates
    LOANS ||--o{ DOCUMENTS : requires
    LOANS ||--o{ DSA_HANDOVERS : triggers
    LOANS ||--o{ AUDIT_EVENTS : tracks
    
    CUSTOMERS {
        string customer_id PK
        string name
        string email
        string phone_encrypted
        string pan_encrypted
        string aadhaar_encrypted
        int age
        string segment
        float monthly_income
        string employment_type
        int job_tenure_months
        boolean kyc_complete
        timestamp created_at
        timestamp updated_at
    }
    
    LOANS {
        string loan_id PK
        string customer_id FK
        string loan_type
        float amount
        int tenure_months
        float rate
        float emi
        string status
        string decision
        json risk_score
        json underwriting_decision
        json sanction_letter
        json kfs
        timestamp created_at
        timestamp updated_at
    }
    
    CONSENTS {
        string consent_id PK
        string customer_id FK
        string session_id
        string status
        array scope
        string channel
        timestamp granted_at
        timestamp expires_at
        timestamp created_at
    }
    
    DOCUMENTS {
        string document_id PK
        string loan_id FK
        string customer_id FK
        string document_type
        string file_name
        string file_url
        int file_size_kb
        string mime_type
        string status
        timestamp uploaded_at
        timestamp verified_at
    }
    
    DSA_HANDOVERS {
        string handover_id PK
        string loan_id FK
        string customer_id FK
        string dsa_ticket_id
        string package_id
        float approved_amount
        string channel
        string status
        string preferred_contact_time
        timestamp created_at
        timestamp assigned_at
    }
    
    AUDIT_EVENTS {
        string event_id PK
        string session_id
        string customer_id FK
        string loan_id FK
        string event_type
        string correlation_id
        json payload_masked
        timestamp timestamp
    }
    
    BUREAU_DATA {
        string bureau_id PK
        string customer_id FK
        int credit_score
        int dpd_months
        int bounce_count
        boolean recent_delinquency
        float pre_approved_limit
        timestamp pulled_at
        timestamp expires_at
    }
    
    CUSTOMERS ||--o{ BUREAU_DATA : has
```

## Collection Indexes

### customers
- customer_id (Primary)
- email (Unique)
- phone_encrypted (Unique)
- pan_encrypted (Unique)

### loans
- loan_id (Primary)
- customer_id (Index)
- status (Index)
- created_at (Index)

### consents
- consent_id (Primary)
- customer_id + session_id (Composite Index)
- status (Index)

### documents
- document_id (Primary)
- loan_id (Index)
- customer_id (Index)
- status (Index)

### audit_events
- event_id (Primary)
- session_id (Index)
- customer_id (Index)
- event_type (Index)
- timestamp (Index)

### dsa_handovers
- handover_id (Primary)
- loan_id (Index)
- status (Index)
- created_at (Index)
