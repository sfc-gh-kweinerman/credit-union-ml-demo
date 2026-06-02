# Credit Union ML Demo on Snowflake

## Overview

This demo showcases how a credit union can build, deploy, and operationalize ML models entirely within Snowflake - replacing external ML platforms with a unified, governed platform.

**Use Cases Demonstrated:**
1. **Member Churn Prediction** - Binary classification: will this member leave?
2. **Next Best Product** - Multi-class classification: what should we recommend?

**Snowflake ML Features Highlighted:**
- Feature Store (centralized, reusable features)
- Model Registry (versioned, governed model objects)
- SQL Inference (`model!predict()` callable from any SQL query)
- Streamlit-in-Snowflake (business-facing dashboard)

---

## Architecture

```mermaid
flowchart LR
    subgraph sources["Raw Data Sources"]
        Members[MEMBERS]
        Accounts[ACCOUNTS]
        Transactions[TRANSACTIONS]
        Deposits[DIRECT_DEPOSITS]
        Products[PRODUCT_HOLDINGS]
    end

    subgraph features["Feature Engineering"]
        MemberFV["MEMBER_FEATURES View - 30 engineered features"]
    end

    subgraph training["Model Training"]
        ChurnModel["Churn Model - XGBoost Binary"]
        NBPModel["Next Best Product - XGBoost Multi-class"]
    end

    subgraph registry["Model Registry"]
        ChurnReg["CHURN_PREDICTOR v1"]
        NBPReg["NEXT_BEST_PRODUCT v1"]
    end

    subgraph inference["Inference and Apps"]
        SQLInf["SQL: model!predict(*)"]
        SiS["Streamlit Dashboard"]
    end

    Members --> MemberFV
    Accounts --> MemberFV
    Transactions --> MemberFV
    Deposits --> MemberFV
    Products --> MemberFV

    MemberFV --> ChurnModel
    MemberFV --> NBPModel

    ChurnModel --> ChurnReg
    NBPModel --> NBPReg

    ChurnReg --> SQLInf
    NBPReg --> SQLInf
    SQLInf --> SiS
```

---

## Repository Structure

```
credit_union_ml_demo/
├── README.md                          # This file
├── setup/
│   ├── 01_create_database.sql         # Database and schema DDL
│   ├── 02_generate_data.sql           # Synthetic data generation
│   ├── 04_deploy_streamlit.sql        # Streamlit deployment DDL
│   └── 99_teardown.sql               # Cleanup script
├── notebook/
│   ├── snowflake.yml                  # Notebook deployment config
│   └── credit_union_ml_demo.ipynb     # Main demo notebook
├── streamlit/
│   └── streamlit_app.py               # Streamlit-in-Snowflake dashboard
└── docs/
    ├── talking_points.md              # Demo script and talking points
    └── architecture.html              # Visual architecture diagram
```

---

## Setup Instructions

### Prerequisites
- Snowflake account with ACCOUNTADMIN or equivalent role
- A warehouse (e.g., `DEMO_WH`)
- snowflake-ml-python package available in notebook runtime

### Step 1: Create Database and Schema
Run `setup/01_create_database.sql` to create `ML_DEMO.CREDIT_UNION`.

### Step 2: Generate Synthetic Data
Run `setup/02_generate_data.sql` to populate:
- `MEMBERS` - 10,000 credit union members
- `ACCOUNTS` - ~20,000 checking/savings/CD accounts
- `TRANSACTIONS` - ~430,000 monthly transaction records
- `DIRECT_DEPOSITS` - ~9,500 paycheck deposit records
- `PRODUCT_HOLDINGS` - ~13,700 product enrollments
- `MEMBER_LABELS` - Ground truth labels for training
- `MEMBER_FEATURES` - 30 engineered features (view)
- `TRAINING_DATA` - Features + labels (view)

### Step 3: Run the Notebook
1. Upload `notebook/credit_union_ml_demo.ipynb` to Snowsight (Projects > Notebooks)
2. Set warehouse, database (`ML_DEMO`), schema (`CREDIT_UNION`), role (`ACCOUNTADMIN`)
3. Add packages: `snowflake-ml-python`, `xgboost`
4. Run all cells in order (~2-3 minutes total)
5. This creates the models and the `MEMBER_SCORES` table

### Step 4: Deploy Streamlit Dashboard
1. Create stage: `CREATE STAGE ML_DEMO.CREDIT_UNION.STREAMLIT_STAGE DIRECTORY=(ENABLE=TRUE);`
2. Upload `streamlit/streamlit_app.py` to the stage
3. Run `setup/04_deploy_streamlit.sql`
4. Open the app from Snowsight > Streamlit

---

## Key Value Propositions

| Concern | Answer |
|---------|--------|
| "Can we migrate from external ML platforms?" | Yes - same algorithms, same accuracy, but models live inside Snowflake |
| "What about governance?" | Models are Snowflake objects - RBAC, audit logs, versioning built in |
| "Do our analysts need Python?" | No - SQL inference: `SELECT churn_predictor!predict(*) FROM members` |
| "What about additional use cases?" | Same pattern - add features to the Feature Store, train a new model |
| "Data movement concerns?" | Zero data movement - features, training, inference all in one platform |
| "How do we monitor model quality?" | Model Monitor with drift detection - set up in minutes |

---

## Next Steps

1. **Proof of Concept** - Bring real data into a secure trial environment
2. **Additional Models** - Same Feature Store features power new use cases
3. **Model Monitoring** - Add drift detection and performance tracking
4. **Automated Retraining** - Schedule monthly retrain via Task DAGs
5. **Cortex Agent Integration** - Natural language interface to model predictions
