# Risk Engine Flow Diagram

```mermaid
flowchart TD
    START([Application Data]) --> RISK[Risk Engine]
    
    subgraph "Credit Score Component (40%)"
        RISK --> CREDIT[Credit Score]
        CREDIT --> CS_CHECK{Score Range}
        CS_CHECK -->|>= 750| CS_40[40 points]
        CS_CHECK -->|700-749| CS_30[30 points]
        CS_CHECK -->|650-699| CS_20[20 points]
        CS_CHECK -->|< 650| CS_10[10 points + Flag]
    end
    
    subgraph "Stability Index (30%)"
        RISK --> STABILITY[Calculate Stability]
        STABILITY --> EMP_TYPE{Employment<br/>Type}
        
        EMP_TYPE -->|Salaried| SAL_CHECK[Check Job Tenure]
        SAL_CHECK --> SAL_STABLE{Salary<br/>Stable?}
        SAL_STABLE -->|Yes| SAL_TREND{Balance<br/>Trend}
        SAL_TREND -->|Stable| SAL_100[100 points]
        SAL_TREND -->|Declining| SAL_75[75 points]
        SAL_TREND -->|Volatile| SAL_85[85 points]
        SAL_STABLE -->|No| SAL_80[80 points]
        
        EMP_TYPE -->|Self-Employed| SE_CHECK[Check Business Vintage]
        SE_CHECK --> SE_INCOME{Income<br/>Stable?}
        SE_INCOME -->|Yes| SE_100[100 points]
        SE_INCOME -->|No| SE_70[70 points]
    end
    
    subgraph "Repayment Index (20%)"
        RISK --> REPAY[Calculate Repayment]
        REPAY --> DPD{DPD<br/>Months}
        DPD -->|0| DPD_100[100 points]
        DPD -->|1| DPD_75[75 points]
        DPD -->|>= 2| DPD_50[50 points]
        
        REPAY --> BOUNCE{Bounce<br/>Count}
        BOUNCE -->|0| BC_100[100 points]
        BOUNCE -->|1| BC_80[80 points]
        BOUNCE -->|>= 2| BC_60[60 points]
    end
    
    subgraph "FOIR Component (10%)"
        RISK --> FOIR[Calculate FOIR]
        FOIR --> FOIR_CHECK{FOIR<br/>Range}
        FOIR_CHECK -->|<= 30%| FOIR_10[10 points]
        FOIR_CHECK -->|30-40%| FOIR_7[7 points]
        FOIR_CHECK -->|> 40%| FOIR_3[3 points + Flag]
    end
    
    CS_40 --> TOTAL[Total Score]
    CS_30 --> TOTAL
    CS_20 --> TOTAL
    CS_10 --> TOTAL
    
    SAL_100 --> TOTAL
    SAL_75 --> TOTAL
    SAL_85 --> TOTAL
    SAL_80 --> TOTAL
    SE_100 --> TOTAL
    SE_70 --> TOTAL
    
    DPD_100 --> TOTAL
    DPD_75 --> TOTAL
    DPD_50 --> TOTAL
    BC_100 --> TOTAL
    BC_80 --> TOTAL
    BC_60 --> TOTAL
    
    FOIR_10 --> TOTAL
    FOIR_7 --> TOTAL
    FOIR_3 --> TOTAL
    
    TOTAL --> BAND{Risk<br/>Band}
    BAND -->|>= 80| LOW[LOW RISK]
    BAND -->|60-79| MEDIUM[MEDIUM RISK]
    BAND -->|40-59| HIGH[HIGH RISK]
    BAND -->|< 40| VERY_HIGH[VERY HIGH RISK]
    
    LOW --> ANOMALY[Anomaly Detection]
    MEDIUM --> ANOMALY
    HIGH --> ANOMALY
    VERY_HIGH --> ANOMALY
    
    ANOMALY --> INCOME_SPIKE{Income<br/>Spike?}
    ANOMALY --> REPEAT{Repeated<br/>Attempts?}
    ANOMALY --> ESCALATION{Amount<br/>Escalation?}
    
    INCOME_SPIKE -->|Yes| FLAG1[Flag: INCOME_SPIKE]
    REPEAT -->|Yes| FLAG2[Flag: REPEATED_ATTEMPTS]
    ESCALATION -->|Yes| FLAG3[Flag: AMOUNT_ESCALATION]
    
    FLAG1 --> RESULT([Risk Score + Flags])
    FLAG2 --> RESULT
    FLAG3 --> RESULT
    INCOME_SPIKE -->|No| RESULT
    REPEAT -->|No| RESULT
    ESCALATION -->|No| RESULT
```
