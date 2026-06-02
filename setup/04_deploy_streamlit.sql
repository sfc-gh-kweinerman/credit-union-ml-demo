-- Credit Union ML Demo: Deploy Streamlit App
-- Run these commands after uploading streamlit_app.py to the stage

USE DATABASE ML_DEMO;
USE SCHEMA CREDIT_UNION;

-- Create stage for Streamlit files
CREATE OR REPLACE STAGE ML_DEMO.CREDIT_UNION.STREAMLIT_STAGE
    DIRECTORY = (ENABLE = TRUE);

-- Upload the app file (do this via Snowsight UI or SnowCLI):
-- PUT file:///path/to/streamlit_app.py @ML_DEMO.CREDIT_UNION.STREAMLIT_STAGE OVERWRITE=TRUE;

-- Create the Streamlit app
CREATE OR REPLACE STREAMLIT ML_DEMO.CREDIT_UNION.MEMBER_INTELLIGENCE_DASHBOARD
    ROOT_LOCATION = '@ML_DEMO.CREDIT_UNION.STREAMLIT_STAGE'
    MAIN_FILE = 'streamlit_app.py'
    QUERY_WAREHOUSE = 'DEMO_WH'
    COMMENT = 'Credit Union Member Intelligence Dashboard - Churn & Next Best Product';
