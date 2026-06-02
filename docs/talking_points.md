# Demo Talking Points & Script

## Meeting Agenda (60 min)

| Time | Section | Artifact |
|------|---------|----------|
| 0:00-0:05 | Introductions, agenda | - |
| 0:05-0:20 | Deck + ML Enablement repo | Slides + sfc-gh-cserrano.github.io/ml-enablement |
| 0:20-0:22 | Architecture diagram | README.md |
| 0:22-0:35 | Notebook walkthrough (live) | credit_union_ml_demo.ipynb |
| 0:35-0:45 | Streamlit dashboard (live) | Member Intelligence Dashboard |
| 0:45-0:55 | Discussion: Migration, roadmap | Talking points below |
| 0:55-1:00 | Next steps, wrap-up | - |

---

## Transition: Deck to Demo (~0:20)

> "So that's the platform overview - Feature Store, Model Registry, distributed training, monitoring, all the way to agentic ML. Now let me show you what this looks like for YOUR use cases. I've built a working demo using your two priority models - Next Best Product and Member Churn - on synthetic data that mimics a credit union member base."

**Show architecture diagram** (README or slide):

> "Here's the data flow. We start with member data - demographics, accounts, transactions, deposits, product holdings. These feed into engineered features - 30 features per member. Those features train two models that get registered in the Model Registry. Once registered, anyone can call them from SQL. And the Streamlit app on the right is what your business users would see."

---

## Notebook Demo Script (~15 min)

### Cell 1-2: Setup & Data Exploration
> "First, let's look at the data. 10,000 members - average age 50, average income $77K, average credit score 710. About 32% are labeled as churn risks based on behavioral signals."

### Cell 3: Feature Store
> "The Feature Store is where we centralize feature engineering. Instead of every model rebuilding features from scratch, we define them once and reuse across models. This member_360_features view has 30 features - demographics, account activity, deposit patterns, product holdings. Your Financial Duress model would use these SAME features plus a few new ones."

### Cell 4: Training Data
> "Now we pull the features joined with labels - 10,000 rows, 30 features. This is what goes into model training."

### Cell 5: Churn Model Training
> "XGBoost binary classifier - this is the same algorithm family DataRobot would select for this type of problem. Training takes about 5 seconds on 10K rows. On real data you'd use distributed training across compute pools for larger datasets."

**Call out the metrics**: accuracy, F1, AUC-ROC

### Cell 6: Next Best Product Training
> "Same approach for Next Best Product - but multi-class. We're predicting which of 7 products a member is most likely to need next: auto loan, mortgage, credit card, etc. This directly mirrors what you have in DataRobot today."

### Cell 7: Model Registry
> "Here's where it gets interesting. We register both models as first-class Snowflake objects. They're now versioned, governed by RBAC, and callable from SQL. No external API, no data movement."

### Cell 8-9: SQL Inference
> "This is the killer feature. Watch this - I call `CHURN_PREDICTOR!PREDICT()` right in a SQL query. Any analyst, any BI tool, any Dynamic Table can score members without touching Python. And we just scored all 10,000 members in one query."

---

## Streamlit Dashboard Script (~10 min)

### Overview Page
> "This is what your member analytics team would see. At a glance: total members, at-risk count, churn rate by region, and recommended products distribution. This is querying the scored table we just created."

### Member Lookup
> "Your branch managers could look up any member. Type in a member ID - immediately see their risk status, demographics, and what product we recommend. All powered by the models we just registered."

### Action Lists
> "And for campaigns - here are your top 50 highest-value at-risk members, sorted by balance. These are the retention calls worth making first. And the cross-sell tab shows non-churning members ready for each product type."

---

## Discussion Points (~10 min)

### DataRobot Migration Path
> "The migration is straightforward: export your DataRobot models, retrain on the same data in Snowflake, register, done. Same algorithms, same features - but now the model lives next to the data."

**Key differentiators vs DataRobot:**
- Zero data movement (data never leaves Snowflake)
- SQL-native inference (no API calls, no serialization overhead)
- Single governance model (RBAC applies to models, features, and data)
- Feature reuse (Feature Store means one set of features feeds all models)

### Financial Duress Detection
> "Notice we already have deposit pattern features - amount, frequency, days since last deposit. Financial Duress Detection is literally adding a few more features to the same Feature Store and training a third model. The infrastructure is already there."

### What's Next
1. POC with real data (30-60 day engagement)
2. Model Monitoring for drift detection
3. Automated retraining pipeline (monthly or on-demand)
4. Cortex Agent that members could ask "Should I refinance?"

---

## Objection Handling

| Objection | Response |
|-----------|----------|
| "DataRobot has auto-ML" | Snowflake supports hyperparameter tuning, distributed training, and experiment tracking. Same automation, native platform. |
| "We need real-time scoring" | SPCS inference services provide REST endpoints with sub-100ms latency. |
| "What about model explainability?" | Model Registry supports SHAP values out of the box. Show feature importance for any prediction. |
| "Our team isn't technical" | SQL inference means anyone who writes SQL can use models. The Streamlit app proves no-code is possible. |
| "Regulatory requirements" | Full lineage from source data to model to prediction. Immutable datasets for audit. RBAC for access control. |
