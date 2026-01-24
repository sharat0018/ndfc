# Agent Flow Diagram

```mermaid
flowchart TD
    START([Loan Application Request]) --> MASTER[Master Orchestrator]
    
    MASTER --> CONSENT{Consent<br/>Granted?}
    CONSENT -->|No| CONSENT_REQ[Return Consent Required]
    CONSENT -->|Yes| SECTOR[Sector Router]
    
    SECTOR --> PRODUCT[Product Router]
    PRODUCT --> SALES[Sales Agent<br/>PL/HL/BL/Vehicle/LAP/LAS]
    
    SALES --> NORMALIZE[Collect & Normalize Data]
    NORMALIZE --> OFFERS[Compute Initial Offers]
    OFFERS --> ELIG[Eligibility Agent]
    
    ELIG --> ELIG_CHECK{Eligible?}
    ELIG_CHECK -->|No| REJECT1[Return Rejected]
    ELIG_CHECK -->|Yes| VERIF[Verification Agent]
    
    VERIF --> KYC{KYC<br/>Complete?}
    KYC -->|No| PENDING[Return Pending KYC]
    KYC -->|Yes| UW[Underwriting Agent]
    
    UW --> RISK[Risk Engine]
    RISK --> FRAUD[Fraud Check]
    FRAUD --> DECISION{Decision?}
    
    DECISION -->|Reject| REJECT2[Return Rejected]
    DECISION -->|Manual Review| ESC[Escalation Agent]
    DECISION -->|Approve/Conditional| CROSS[Cross-Sell Agent]
    
    CROSS --> PACKAGES[Generate Packages]
    PACKAGES --> SANCTION[Generate Sanction + KFS]
    SANCTION --> AUDIT[Log Audit Event]
    AUDIT --> SUCCESS([Return Approval])
    
    ESC --> MANUAL[Manual Review Queue]
    MANUAL --> END1([End])
    
    REJECT1 --> END2([End])
    REJECT2 --> END3([End])
    PENDING --> END4([End])
    CONSENT_REQ --> END5([End])
    SUCCESS --> END6([End])
```
