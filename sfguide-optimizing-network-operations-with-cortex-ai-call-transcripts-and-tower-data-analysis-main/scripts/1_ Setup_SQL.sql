ALTER SESSION SET query_tag = '{"origin":"sf_sit-is","name":"telco_opt_nw_ops","version":{"major":1, "minor":0},"attributes":{"is_quickstart":0, "source":"sql"}}';

select current_role();

-- Switch to ACCOUNTADMIN role
USE ROLE ACCOUNTADMIN;

-- -- Create a new role for data scientists
-- CREATE OR REPLACE ROLE TELCO_NETWORK_OPTIMIZATION_ANALYST;
-- drop role TELCO_NETWORK_OPTIMIZATION_ANALYST;

CREATE ROLE ROLE_TELECOM_DATA_ENGINEER;

-- set my_user_var variable to equal the logged-in user
SET my_user_var = (SELECT  '"' || CURRENT_USER() || '"' );

-- Grant role to current user
GRANT ROLE ROLE_TELECOM_DATA_ENGINEER TO USER identifier($my_user_var);

-- Create a warehouse with specified configuration
CREATE OR REPLACE WAREHOUSE TELCO_NETWORK_OPTIMIZATION_ANALYST_WH 
    SCALING_POLICY = 'STANDARD', 
    WAREHOUSE_SIZE = 'XSMALL', 
    WAREHOUSE_TYPE = 'STANDARD', 
    AUTO_RESUME = true, 
    AUTO_SUSPEND = 60, 
    MAX_CONCURRENCY_LEVEL = 8, 
    STATEMENT_TIMEOUT_IN_SECONDS = 172800;

-- Create a database
CREATE OR REPLACE DATABASE TELCO_NETWORK_OPTIMIZATION_PROD;

-- Create schema within the database
CREATE SCHEMA TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE;

-- Create schema within the database
CREATE SCHEMA TELCO_NETWORK_OPTIMIZATION_PROD.SILVER;

-- Create schema within the database
CREATE SCHEMA TELCO_NETWORK_OPTIMIZATION_PROD.GOLD;

-- Create or replace a CSV file format in the RAW_POS schema
CREATE OR REPLACE FILE FORMAT TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.FF_CSV_TELCO_NW_OPT
    TYPE = 'csv'
    NULL_IF = ('NULL', 'null', '', '\N', '\\N')
    FIELD_OPTIONALLY_ENCLOSED_BY = '"'
    SKIP_HEADER = 1; 

-- Create or replace an S3 stage in the RAW schema
CREATE OR REPLACE STAGE TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.S3LOAD_TELCO_NW_OPT_STAGE
    COMMENT = 'Quickstarts S3 Stage Connection',
    URL = 's3://sfquickstarts/sfguide_optimizing_network_operations_with_cortex_ai_call_transcripts_and_tower_data_analysis/',
    FILE_FORMAT = TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.FF_CSV_TELCO_NW_OPT;


-- -- Create or replace an S3 stage in the RAW schema
-- CREATE OR REPLACE STAGE TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.S3LOAD_TELCO_NW
--     COMMENT = 'Quickstarts S3 Stage Connection',
--     URL = 's3://sfquickstarts/',
--     FILE_FORMAT = TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.CSV_TELCO_NW_OPT;


    
-- Enable Cortex feature on the cross region
ALTER ACCOUNT SET CORTEX_ENABLED_CROSS_REGION = 'AWS_US';
ALTER ACCOUNT SET CORTEX_ENABLED_CROSS_REGION = 'ANY_REGION';


-- Grant privileges on the DATABASE to the ANALYST role
GRANT ALL ON DATABASE TELCO_NETWORK_OPTIMIZATION_PROD TO ROLE ROLE_TELECOM_DATA_ENGINEER;

-- Grant privileges on SCHEMA to the ANALYST role
GRANT ALL ON SCHEMA TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE TO ROLE ROLE_TELECOM_DATA_ENGINEER;

-- Grant privileges on ALL TABLES in SCHEMA to the ANALYST role
GRANT ALL ON ALL TABLES IN SCHEMA TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE TO ROLE ROLE_TELECOM_DATA_ENGINEER;

-- Grant privileges on the WAREHOUSE to the ANALYST role
GRANT ALL ON WAREHOUSE TELCO_NETWORK_OPTIMIZATION_ANALYST_WH TO ROLE ROLE_TELECOM_DATA_analyst;

-- Create stage to host Cortex Analyst Semantic Model yaml file
CREATE STAGE IF NOT EXISTS TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.DATA DIRECTORY = (ENABLE = TRUE) ENCRYPTION = (TYPE = 'SNOWFLAKE_SSE');
GRANT READ, WRITE ON STAGE TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.data TO ROLE ROLE_TELECOM_DATA_ENGINEER;






