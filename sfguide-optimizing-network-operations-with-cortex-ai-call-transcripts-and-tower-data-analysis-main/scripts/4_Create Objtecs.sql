USE DATABASE TELCO_NETWORK_OPTIMIZATION_PROD;

USE SCHEMA BRONZE;

USE WAREHOUSE TELCO_NETWORK_OPTIMIZATION_ANALYST_WH;

create or replace tag TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_email_tag comment = 'Tag for email PII data';
create or replace tag TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_other_tag comment = 'Tag for other PII data';

show tags;

create or replace masking policy TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.mask_email_data as (val string)
returns string ->
    CASE
      WHEN val IS NULL THEN NULL
      WHEN current_role() IN ('ROLE_TELECOM_DATA_ENGINEER','ACCOUNTADMIN','ROLE_TELECOM_MASKED_VIEWER') THEN val
      WHEN current_role() IN ('ROLE_TELECOM_DATA_ANALYST') THEN sha2(val) -- leave email domain unmasked
      ELSE '********'
    END;
    
create or replace masking policy TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.mask_other_data as (val string)
returns string ->
    CASE
      WHEN val IS NULL THEN NULL
      WHEN current_role() IN ('ROLE_TELECOM_DATA_ENGINEER','ACCOUNTADMIN','ROLE_TELECOM_MASKED_VIEWER') THEN val
      WHEN current_role() IN ('ROLE_TELECOM_DATA_ANALYST') THEN sha2(val) -- leave email domain unmasked
      ELSE '********'
    END;
    

alter tag TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_email_tag set masking policy TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.mask_email_data;

alter tag TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_other_tag set masking policy TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.mask_other_data;

CREATE OR REPLACE TABLE TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.CELL_TOWER_RAW (
CELL_ID NUMBER(38,0) COMMENT 'Unique identifier for the cell tower',
CALL_RELEASE_CODE NUMBER(38,0) COMMENT 'Code indicating why a call ended',
LOOKUP_ID NUMBER(38,0) COMMENT 'Reference number for mapping or joining with other tables',
HOME_NETWORK_TAP_CODE VARCHAR(16777216) COMMENT 'Code for the home network tap',
SERVING_NETWORK_TAP_CODE VARCHAR(16777216) COMMENT 'Code for the network currently serving the user',
IMSI_PREFIX NUMBER(38,0) COMMENT 'First part of the userâ€™s SIM card number',
IMEI_PREFIX NUMBER(38,0) COMMENT 'First part of the deviceâ€™s unique identifier',
HOME_NETWORK_NAME VARCHAR(16777216) COMMENT 'Name of the userâ€™s home network',
HOME_NETWORK_COUNTRY VARCHAR(16777216) COMMENT 'Country of the home network',
BID_SERVING_NETWORK NUMBER(38,0) COMMENT 'Identifier for the serving network',
BID_DESCRIPTION VARCHAR(16777216) COMMENT 'Description of the serving network',
SERVICE_CATEGORY VARCHAR(16777216) COMMENT 'Category of the service (e.g., GPRS, SMS)',
CALL_EVENT_DESCRIPTION VARCHAR(16777216) COMMENT 'Description of the call event',
ORIG_ID NUMBER(38,0) COMMENT 'Originating identifier',
EVENT_DATE DATE COMMENT 'Date of the event (YYYY-MM-DD)',
IMSI_SUFFIX NUMBER(38,0) COMMENT 'Last part of the userâ€™s SIM card number',
IMEI_SUFFIX NUMBER(38,0) COMMENT 'Last part of the deviceâ€™s unique identifier',
LOCATION_AREA_CODE NUMBER(38,0) COMMENT 'Code for the location area',
CHARGED_UNITS NUMBER(38,0) COMMENT 'Number of charged units',
MSISDN NUMBER(38,0) COMMENT 'Userâ€™s phone number',
EVENT_DTTM TIMESTAMP_NTZ(9) COMMENT 'Date and time of the event (YYYY-MM-DD HH:MM:SS)',
CALL_ID VARCHAR(16777216) COMMENT 'Unique identifier for the call',
CAUSE_CODE_SHORT_DESCRIPTION VARCHAR(16777216) COMMENT 'Short description of the call release cause',
CAUSE_CODE_LONG_DESCRIPTION VARCHAR(16777216) COMMENT 'Detailed description of the call release cause',
CELL_LATITUDE NUMBER(38,9) COMMENT 'Latitude of the cell tower',
CELL_LONGITUDE NUMBER(38,9) COMMENT 'Longitude of the cell tower',
SENDER_NAME VARCHAR(16777216) COMMENT 'Name of the sender (network element)',
VENDOR_NAME VARCHAR(16777216) COMMENT 'Name of the equipment vendor',
HOSTNAME VARCHAR(16777216) COMMENT 'Hostname of the network element',
TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Timestamp of the record',
DURATION NUMBER(38,0) COMMENT 'Duration of the event (seconds)',
MANAGED_ELEMENT NUMBER(38,0) COMMENT 'Identifier for the managed network element',
ENODEB_FUNCTION NUMBER(38,0) COMMENT 'Identifier for the eNodeB function',
WINDOW_START_AT TIMESTAMP_NTZ(9) COMMENT 'Start time of the measurement window',
WINDOW_END_AT TIMESTAMP_NTZ(9) COMMENT 'End time of the measurement window',
INDEX VARCHAR(16777216) COMMENT 'Index or sequence number',
UE_MEAS_CONTROL NUMBER(38,0) COMMENT 'User Equipment measurement control parameter',
PM_UE_MEAS_CONTROL NUMBER(38,0) COMMENT 'Performance Management: UE measurement control',
PM_ACTIVE_UE_DL_MAX NUMBER(38,2) COMMENT 'Max number of active UEs in downlink',
PM_ACTIVE_UE_DL_SUM NUMBER(38,2) COMMENT 'Sum of active UEs in downlink',
PM_ACTIVE_UE_UL_MAX NUMBER(38,2) COMMENT 'Max number of active UEs in uplink',
PM_ACTIVE_UE_UL_SUM NUMBER(38,2) COMMENT 'Sum of active UEs in uplink',
PM_RRC_CONN_MAX NUMBER(38,2) COMMENT 'Max number of RRC connections',
PM_PDCP_LAT_TIME_DL NUMBER(38,2) COMMENT 'PDCP latency time downlink',
PM_PDCP_LAT_PKT_TRANS_DL NUMBER(38,2) COMMENT 'PDCP latency packet transmission downlink',
PM_PDCP_LAT_TIME_UL VARCHAR(16777216) COMMENT 'PDCP latency time uplink',
PM_PDCP_LAT_PKT_TRANS_UL VARCHAR(16777216) COMMENT 'PDCP latency packet transmission uplink',
PM_UE_THP_TIME_DL NUMBER(38,2) COMMENT 'UE throughput time downlink',
PM_PDCP_VOL_DL_DRB NUMBER(38,2) COMMENT 'PDCP volume downlink DRB',
PM_PDCP_VOL_DL_DRB_LAST_TTI NUMBER(38,2) COMMENT 'PDCP volume downlink DRB last TTI',
PM_UE_MEAS_RSRP_DELTA_INTRA_FREQ1 NUMBER(38,0) COMMENT 'UE measurement RSRP delta intra-frequency 1',
PM_UE_MEAS_RSRP_SERV_INTRA_FREQ1 NUMBER(38,0) COMMENT 'UE measurement RSRP serving intra-frequency 1',
PM_UE_MEAS_RSRQ_DELTA_INTRA_FREQ1 NUMBER(38,0) COMMENT 'UE measurement RSRQ delta intra-frequency 1',
PM_UE_MEAS_RSRQ_SERV_INTRA_FREQ1 NUMBER(38,0) COMMENT 'UE measurement RSRQ serving intra-frequency 1',
PM_ERAB_REL_ABNORMAL_ENB_ACT NUMBER(38,2) COMMENT 'Abnormal E-RAB releases by eNB (active)',
PM_ERAB_REL_ABNORMAL_ENB NUMBER(38,2) COMMENT 'Abnormal E-RAB releases by eNB',
PM_ERAB_REL_NORMAL_ENB NUMBER(38,2) COMMENT 'Normal E-RAB releases by eNB',
PM_ERAB_REL_MME NUMBER(38,2) COMMENT 'E-RAB releases by MME',
PM_RRC_CONN_ESTAB_SUCC NUMBER(38,2) COMMENT 'Successful RRC connection establishments',
PM_RRC_CONN_ESTAB_ATT NUMBER(38,2) COMMENT 'RRC connection establishment attempts',
PM_RRC_CONN_ESTAB_ATT_REATT NUMBER(38,2) COMMENT 'RRC connection establishment re-attempts',
PM_S1_SIG_CONN_ESTAB_SUCC NUMBER(38,2) COMMENT 'Successful S1 signaling connection establishments',
PM_S1_SIG_CONN_ESTAB_ATT NUMBER(38,2) COMMENT 'S1 signaling connection establishment attempts',
PM_ERAB_ESTAB_SUCC_INIT NUMBER(38,2) COMMENT 'Initial successful E-RAB establishments',
PM_ERAB_ESTAB_ATT_INIT NUMBER(38,2) COMMENT 'Initial E-RAB establishment attempts',
PM_PRB_UTIL_DL NUMBER(38,2) COMMENT 'PRB utilization downlink',
PM_PRB_UTIL_UL NUMBER(38,2) COMMENT 'PRB utilization uplink',
UNIQUE_ID VARCHAR(16777216) COMMENT 'Unique identifier for the record',
METADATA_FILENAME VARCHAR COMMENT 'Source file name from Snowflake metadata',
METADATA_FILE_ROW_NUMBER NUMBER COMMENT 'Row number in source file from Snowflake metadata',
METADATA_FILE_LAST_MODIFIED TIMESTAMP_NTZ COMMENT 'Source file last modified timestamp',
METADATA_START_SCAN_TIME TIMESTAMP_LTZ COMMENT 'Snowflake scan start time for the load'
);

CREATE OR REPLACE STREAM BRONZE.STRM_CELL_TOWER_RAW ON TABLE TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.CELL_TOWER_RAW APPEND_ONLY = TRUE;

CREATE OR REPLACE TABLE TELCO_NETWORK_OPTIMIZATION_PROD.SILVER.CELL_TOWER_STG (
CELL_ID NUMBER(38,0) COMMENT 'Unique identifier for the cell tower',
CALL_RELEASE_CODE NUMBER(38,0) COMMENT 'Code indicating why a call ended',
LOOKUP_ID NUMBER(38,0) COMMENT 'Reference number for mapping or joining with other tables',
HOME_NETWORK_TAP_CODE VARCHAR COMMENT 'Code for the home network tap',
SERVING_NETWORK_TAP_CODE VARCHAR COMMENT 'Code for the network currently serving the user',
IMSI_PREFIX NUMBER(38,0)
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.PII_OTHER_TAG = 'IMSI_PREFIX')
  COMMENT 'First part of the user’s SIM card number',
IMEI_PREFIX NUMBER(38,0)
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.PII_OTHER_TAG = 'IMEI_PREFIX')
  COMMENT 'First part of the device’s unique identifier',
HOME_NETWORK_NAME VARCHAR COMMENT 'Name of the user’s home network',
HOME_NETWORK_COUNTRY VARCHAR COMMENT 'Country of the home network',
BID_SERVING_NETWORK NUMBER(38,0) COMMENT 'Identifier for the serving network',
BID_DESCRIPTION VARCHAR COMMENT 'Description of the serving network',
SERVICE_CATEGORY VARCHAR COMMENT 'Category of the service',
CALL_EVENT_DESCRIPTION VARCHAR COMMENT 'Description of the call event',
ORIG_ID NUMBER(38,0) COMMENT 'Originating identifier',
EVENT_DATE DATE COMMENT 'Date of the event',
IMSI_SUFFIX NUMBER(38,0)
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.PII_OTHER_TAG = 'IMSI_SUFFIX')
  COMMENT 'Last part of the user’s SIM card number',
IMEI_SUFFIX NUMBER(38,0)
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.PII_OTHER_TAG = 'IMEI_SUFFIX')
  COMMENT 'Last part of the device’s unique identifier',
LOCATION_AREA_CODE NUMBER(38,0) COMMENT 'Code for the location area',
CHARGED_UNITS NUMBER(38,0) COMMENT 'Number of charged units',
MSISDN NUMBER(38,0)
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.PII_OTHER_TAG = 'MSISDN')
  COMMENT 'User’s phone number',
EVENT_DTTM TIMESTAMP_NTZ(9) COMMENT 'Date and time of the event',
CALL_ID VARCHAR COMMENT 'Unique identifier for the call',
CAUSE_CODE_SHORT_DESCRIPTION VARCHAR COMMENT 'Short description of the call release cause',
CAUSE_CODE_LONG_DESCRIPTION VARCHAR COMMENT 'Detailed description of the call release cause',
CELL_LATITUDE NUMBER(38,9) COMMENT 'Latitude of the cell tower',
CELL_LONGITUDE NUMBER(38,9) COMMENT 'Longitude of the cell tower',
SENDER_NAME VARCHAR COMMENT 'Name of the sender',
VENDOR_NAME VARCHAR COMMENT 'Name of the equipment vendor',
HOSTNAME VARCHAR COMMENT 'Hostname of the network element',
TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Timestamp of the record',
DURATION NUMBER(38,0) COMMENT 'Duration of the event',
MANAGED_ELEMENT NUMBER(38,0) COMMENT 'Identifier for the managed network element',
ENODEB_FUNCTION NUMBER(38,0) COMMENT 'Identifier for the eNodeB function',
WINDOW_START_AT TIMESTAMP_NTZ(9) COMMENT 'Start time of the measurement window',
WINDOW_END_AT TIMESTAMP_NTZ(9) COMMENT 'End time of the measurement window',
INDEX VARCHAR COMMENT 'Index or sequence number',
UE_MEAS_CONTROL NUMBER(38,0) COMMENT 'User Equipment measurement control parameter',
PM_UE_MEAS_CONTROL NUMBER(38,0) COMMENT 'Performance Management: UE measurement control',
PM_ACTIVE_UE_DL_MAX NUMBER(38,2) COMMENT 'Max number of active UEs in downlink',
PM_ACTIVE_UE_DL_SUM NUMBER(38,2) COMMENT 'Sum of active UEs in downlink',
PM_ACTIVE_UE_UL_MAX NUMBER(38,2) COMMENT 'Max number of active UEs in uplink',
PM_ACTIVE_UE_UL_SUM NUMBER(38,2) COMMENT 'Sum of active UEs in uplink',
PM_RRC_CONN_MAX NUMBER(38,2) COMMENT 'Max number of RRC connections',
PM_PDCP_LAT_TIME_DL NUMBER(38,2) COMMENT 'PDCP latency time downlink',
PM_PDCP_LAT_PKT_TRANS_DL NUMBER(38,2) COMMENT 'PDCP latency packet transmission downlink',
PM_PDCP_LAT_TIME_UL VARCHAR COMMENT 'PDCP latency time uplink',
PM_PDCP_LAT_PKT_TRANS_UL VARCHAR COMMENT 'PDCP latency packet transmission uplink',
PM_UE_THP_TIME_DL NUMBER(38,2) COMMENT 'UE throughput time downlink',
PM_PDCP_VOL_DL_DRB NUMBER(38,2) COMMENT 'PDCP volume downlink DRB',
PM_PDCP_VOL_DL_DRB_LAST_TTI NUMBER(38,2) COMMENT 'PDCP volume downlink DRB last TTI',
PM_UE_MEAS_RSRP_DELTA_INTRA_FREQ1 NUMBER(38,0),
PM_UE_MEAS_RSRP_SERV_INTRA_FREQ1 NUMBER(38,0),
PM_UE_MEAS_RSRQ_DELTA_INTRA_FREQ1 NUMBER(38,0),
PM_UE_MEAS_RSRQ_SERV_INTRA_FREQ1 NUMBER(38,0),
PM_ERAB_REL_ABNORMAL_ENB_ACT NUMBER(38,2),
PM_ERAB_REL_ABNORMAL_ENB NUMBER(38,2),
PM_ERAB_REL_NORMAL_ENB NUMBER(38,2),
PM_ERAB_REL_MME NUMBER(38,2),
PM_RRC_CONN_ESTAB_SUCC NUMBER(38,2),
PM_RRC_CONN_ESTAB_ATT NUMBER(38,2),
PM_RRC_CONN_ESTAB_ATT_REATT NUMBER(38,2),
PM_S1_SIG_CONN_ESTAB_SUCC NUMBER(38,2),
PM_S1_SIG_CONN_ESTAB_ATT NUMBER(38,2),
PM_ERAB_ESTAB_SUCC_INIT NUMBER(38,2),
PM_ERAB_ESTAB_ATT_INIT NUMBER(38,2),
PM_PRB_UTIL_DL NUMBER(38,2),
PM_PRB_UTIL_UL NUMBER(38,2),
UNIQUE_ID VARCHAR COMMENT 'Unique identifier for the record',
HASH_METADATA_DETAILS VARCHAR COMMENT 'Unique value of each record',
METADATA_FILENAME VARCHAR COMMENT 'Source file name'
);


CREATE OR REPLACE STREAM SILVER.STRM_CELL_TOWER_SILVER ON TABLE TELCO_NETWORK_OPTIMIZATION_PROD.SILVER.CELL_TOWER_STG APPEND_ONLY = TRUE;

CREATE OR REPLACE TABLE TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS(
CELL_ID NUMBER(38,0) COMMENT 'Unique identifier for the cell tower',
CALL_RELEASE_CODE NUMBER(38,0) COMMENT 'Code indicating why a call ended',
LOOKUP_ID NUMBER(38,0) COMMENT 'Reference number for mapping or joining with other tables',
HOME_NETWORK_TAP_CODE VARCHAR COMMENT 'Code for the home network tap',
SERVING_NETWORK_TAP_CODE VARCHAR COMMENT 'Code for the network currently serving the user',
IMSI_PREFIX NUMBER(38,0)
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.PII_OTHER_TAG = 'IMSI_PREFIX')
  COMMENT 'First part of the user’s SIM card number',
IMEI_PREFIX NUMBER(38,0)
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.PII_OTHER_TAG = 'IMEI_PREFIX')
  COMMENT 'First part of the device’s unique identifier',
HOME_NETWORK_NAME VARCHAR COMMENT 'Name of the user’s home network',
HOME_NETWORK_COUNTRY VARCHAR COMMENT 'Country of the home network',
BID_SERVING_NETWORK NUMBER(38,0) COMMENT 'Identifier for the serving network',
BID_DESCRIPTION VARCHAR COMMENT 'Description of the serving network',
SERVICE_CATEGORY VARCHAR COMMENT 'Category of the service',
CALL_EVENT_DESCRIPTION VARCHAR COMMENT 'Description of the call event',
ORIG_ID NUMBER(38,0) COMMENT 'Originating identifier',
EVENT_DATE DATE COMMENT 'Date of the event',
IMSI_SUFFIX NUMBER(38,0)
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.PII_OTHER_TAG = 'IMSI_SUFFIX')
  COMMENT 'Last part of the user’s SIM card number',
IMEI_SUFFIX NUMBER(38,0)
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.PII_OTHER_TAG = 'IMEI_SUFFIX')
  COMMENT 'Last part of the device’s unique identifier',
LOCATION_AREA_CODE NUMBER(38,0) COMMENT 'Code for the location area',
CHARGED_UNITS NUMBER(38,0) COMMENT 'Number of charged units',
MSISDN NUMBER(38,0)
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.PII_OTHER_TAG = 'MSISDN')
  COMMENT 'User’s phone number',
EVENT_DTTM TIMESTAMP_NTZ(9) COMMENT 'Date and time of the event',
CALL_ID VARCHAR COMMENT 'Unique identifier for the call',
CAUSE_CODE_SHORT_DESCRIPTION VARCHAR COMMENT 'Short description of the call release cause',
CAUSE_CODE_LONG_DESCRIPTION VARCHAR COMMENT 'Detailed description of the call release cause',
CELL_LATITUDE NUMBER(38,9) COMMENT 'Latitude of the cell tower',
CELL_LONGITUDE NUMBER(38,9) COMMENT 'Longitude of the cell tower',
SENDER_NAME VARCHAR COMMENT 'Name of the sender',
VENDOR_NAME VARCHAR COMMENT 'Name of the equipment vendor',
HOSTNAME VARCHAR COMMENT 'Hostname of the network element',
TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Timestamp of the record',
DURATION NUMBER(38,0) COMMENT 'Duration of the event',
MANAGED_ELEMENT NUMBER(38,0) COMMENT 'Identifier for the managed network element',
ENODEB_FUNCTION NUMBER(38,0) COMMENT 'Identifier for the eNodeB function',
WINDOW_START_AT TIMESTAMP_NTZ(9) COMMENT 'Start time of the measurement window',
WINDOW_END_AT TIMESTAMP_NTZ(9) COMMENT 'End time of the measurement window',
INDEX VARCHAR COMMENT 'Index or sequence number',
UE_MEAS_CONTROL NUMBER(38,0) COMMENT 'User Equipment measurement control parameter',
PM_UE_MEAS_CONTROL NUMBER(38,0) COMMENT 'Performance Management: UE measurement control',
PM_ACTIVE_UE_DL_MAX NUMBER(38,2) COMMENT 'Max number of active UEs in downlink',
PM_ACTIVE_UE_DL_SUM NUMBER(38,2) COMMENT 'Sum of active UEs in downlink',
PM_ACTIVE_UE_UL_MAX NUMBER(38,2) COMMENT 'Max number of active UEs in uplink',
PM_ACTIVE_UE_UL_SUM NUMBER(38,2) COMMENT 'Sum of active UEs in uplink',
PM_RRC_CONN_MAX NUMBER(38,2) COMMENT 'Max number of RRC connections',
PM_PDCP_LAT_TIME_DL NUMBER(38,2) COMMENT 'PDCP latency time downlink',
PM_PDCP_LAT_PKT_TRANS_DL NUMBER(38,2) COMMENT 'PDCP latency packet transmission downlink',
PM_PDCP_LAT_TIME_UL VARCHAR COMMENT 'PDCP latency time uplink',
PM_PDCP_LAT_PKT_TRANS_UL VARCHAR COMMENT 'PDCP latency packet transmission uplink',
PM_UE_THP_TIME_DL NUMBER(38,2) COMMENT 'UE throughput time downlink',
PM_PDCP_VOL_DL_DRB NUMBER(38,2) COMMENT 'PDCP volume downlink DRB',
PM_PDCP_VOL_DL_DRB_LAST_TTI NUMBER(38,2) COMMENT 'PDCP volume downlink DRB last TTI',
PM_UE_MEAS_RSRP_DELTA_INTRA_FREQ1 NUMBER(38,0),
PM_UE_MEAS_RSRP_SERV_INTRA_FREQ1 NUMBER(38,0),
PM_UE_MEAS_RSRQ_DELTA_INTRA_FREQ1 NUMBER(38,0),
PM_UE_MEAS_RSRQ_SERV_INTRA_FREQ1 NUMBER(38,0),
PM_ERAB_REL_ABNORMAL_ENB_ACT NUMBER(38,2),
PM_ERAB_REL_ABNORMAL_ENB NUMBER(38,2),
PM_ERAB_REL_NORMAL_ENB NUMBER(38,2),
PM_ERAB_REL_MME NUMBER(38,2),
PM_RRC_CONN_ESTAB_SUCC NUMBER(38,2),
PM_RRC_CONN_ESTAB_ATT NUMBER(38,2),
PM_RRC_CONN_ESTAB_ATT_REATT NUMBER(38,2),
PM_S1_SIG_CONN_ESTAB_SUCC NUMBER(38,2),
PM_S1_SIG_CONN_ESTAB_ATT NUMBER(38,2),
PM_ERAB_ESTAB_SUCC_INIT NUMBER(38,2),
PM_ERAB_ESTAB_ATT_INIT NUMBER(38,2),
PM_PRB_UTIL_DL NUMBER(38,2),
PM_PRB_UTIL_UL NUMBER(38,2),
UNIQUE_ID VARCHAR COMMENT 'Unique identifier for the record',
HASH_METADATA_DETAILS VARCHAR COMMENT 'Unique value of each record'
);


-- Create or replace the SUPPORT_TICKETS table in the RAW schema
CREATE OR REPLACE TABLE TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.SUPPORT_TICKETS_RAW (
TICKET_ID VARCHAR(60) COMMENT 'Unique identifier for each support ticket',
CUSTOMER_NAME VARCHAR(60) COMMENT 'Name of the customer who raised the ticket',
CUSTOMER_EMAIL VARCHAR(60) COMMENT 'Email address of the customer',
SERVICE_TYPE VARCHAR(60) COMMENT 'Type of service related to the ticket (e.g., Cellular, Business Internet, Home Internet)',
REQUEST VARCHAR(16777216) COMMENT 'Detailed description of the customerâ€™s issue or request',
CONTACT_PREFERENCE VARCHAR(60) COMMENT 'Preferred method of communication (e.g., Email, Text Message)',
CELL_ID NUMBER(38,0) COMMENT 'Identifier for the cell tower associated with the request',
METADATA_FILENAME VARCHAR COMMENT 'Source file name from Snowflake metadata',
METADATA_FILE_ROW_NUMBER NUMBER COMMENT 'Row number in source file from Snowflake metadata',
METADATA_FILE_LAST_MODIFIED TIMESTAMP_NTZ COMMENT 'Source file last modified timestamp',
METADATA_START_SCAN_TIME TIMESTAMP_LTZ COMMENT 'Snowflake scan start time for the load'
);

CREATE OR REPLACE STREAM BRONZE.STRM_SUPPORT_TICKETS_RAW ON TABLE TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.SUPPORT_TICKETS_RAW  APPEND_ONLY = TRUE;

--drop table  TELCO_NETWORK_OPTIMIZATION_PROD.SILVER.SUPPORT_TICKETS_STG;
CREATE OR REPLACE TABLE TELCO_NETWORK_OPTIMIZATION_PROD.SILVER.SUPPORT_TICKETS_STG (
TICKET_ID VARCHAR(60) COMMENT 'Unique identifier for each support ticket',
CUSTOMER_NAME VARCHAR(60) 
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_other_tag = 'CUSTOMER_NAME')
  COMMENT 'Name of the customer who raised the ticket',
CUSTOMER_EMAIL VARCHAR(60) 
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_email_tag = 'CUSTOMER_EMAIL')
  COMMENT 'Email address of the customer' ,
SERVICE_TYPE VARCHAR(60) COMMENT 'Type of service related to the ticket (e.g., Cellular, Business Internet, Home Internet)',
REQUEST VARCHAR(16777216) COMMENT 'Detailed description of the customerâ€™s issue or request',
CONTACT_PREFERENCE VARCHAR(60) COMMENT 'Preferred method of communication (e.g., Email, Text Message)',
CELL_ID NUMBER(38,0) COMMENT 'Identifier for the cell tower associated with the request',
_HASHVALUE VARCHAR(16777216),
METADATA_FILENAME VARCHAR COMMENT 'Source file name from Snowflake metadata'
);

CREATE OR REPLACE STREAM SILVER.STRM_SUPPORT_TICKETS_STG ON TABLE TELCO_NETWORK_OPTIMIZATION_PROD.SILVER.SUPPORT_TICKETS_STG  APPEND_ONLY = TRUE;

CREATE OR REPLACE TABLE TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.SUPPORT_TICKETS_ODS (
TICKET_ID VARCHAR(60) COMMENT 'Unique identifier for each support ticket',
CUSTOMER_NAME VARCHAR(60) 
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_other_tag = 'CUSTOMER_NAME')
  COMMENT 'Name of the customer who raised the ticket',
CUSTOMER_EMAIL VARCHAR(60) 
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_email_tag = 'CUSTOMER_EMAIL')
  COMMENT 'Email address of the customer' ,
SERVICE_TYPE VARCHAR(60) COMMENT 'Type of service related to the ticket (e.g., Cellular, Business Internet, Home Internet)',
REQUEST VARCHAR(16777216) COMMENT 'Detailed description of the customerâ€™s issue or request',
CONTACT_PREFERENCE VARCHAR(60) COMMENT 'Preferred method of communication (e.g., Email, Text Message)',
CELL_ID NUMBER(38,0) COMMENT 'Identifier for the cell tower associated with the request',
_HASHVALUE VARCHAR(16777216),
        CREATED_AT DATETIME,
        UPDATED_AT DATETIME
);


-- Create or replace the CUSTOMER_LOYALTY table in the RAW schema
CREATE OR REPLACE TABLE TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.CUSTOMER_LOYALTY_RAW (
ID NUMBER(19,0) COMMENT 'Unique customer identifier in loyalty system',
FIRST_NAME VARCHAR(16777216) COMMENT 'Customer''s given name',
LAST_NAME VARCHAR(16777216) COMMENT 'Customer''s family name',
EMAIL VARCHAR(16777216) COMMENT 'Customer''s email address used for communication and account login',
GENDER VARCHAR(16777216) COMMENT 'Self-reported gender identity of the customer',
STATUS VARCHAR(16777216) COMMENT 'Loyalty tier/status assigned to the customer (e.g., Bronze, Silver, Gold, None)',
ADDRESS VARCHAR(16777216) COMMENT 'Customer''s mailing address',
PHONE_NUMBER VARCHAR(60) COMMENT 'Customer''s contact phone number',
POINTS NUMBER(19,0) COMMENT 'Accumulated loyalty points balance',
METADATA_FILENAME VARCHAR COMMENT 'Source file name from Snowflake metadata',
METADATA_FILE_ROW_NUMBER NUMBER COMMENT 'Row number in source file from Snowflake metadata',
METADATA_FILE_LAST_MODIFIED TIMESTAMP_NTZ COMMENT 'Source file last modified timestamp',
METADATA_START_SCAN_TIME TIMESTAMP_LTZ COMMENT 'Snowflake scan start time for the load'
);


CREATE OR REPLACE STREAM BRONZE.STRM_CUSTOMER_LOYALTY_RAW ON TABLE TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.CUSTOMER_LOYALTY_RAW APPEND_ONLY = TRUE;

CREATE OR REPLACE TABLE TELCO_NETWORK_OPTIMIZATION_PROD.SILVER.CUSTOMER_LOYALTY_STG (
ID NUMBER(19,0) COMMENT 'Unique customer identifier in loyalty system',
FIRST_NAME VARCHAR(16777216)
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_other_tag = 'CUSTOMER_EMAIL')
  COMMENT 'Customer''s given name',
LAST_NAME VARCHAR(16777216) 
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_other_tag = 'CUSTOMER_EMAIL')
  COMMENT 'Customer''s family name',
EMAIL VARCHAR(16777216) 
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_email_tag = 'CUSTOMER_EMAIL')
  COMMENT 'Customer''s email address used for communication and account login',
GENDER VARCHAR(16777216) COMMENT 'Self-reported gender identity of the customer',
STATUS VARCHAR(16777216) COMMENT 'Loyalty tier/status assigned to the customer (e.g., Bronze, Silver, Gold, None)',
ADDRESS VARCHAR(16777216) 
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_other_tag = 'CUSTOMER_EMAIL')
  COMMENT 'Customer''s mailing address',
PHONE_NUMBER VARCHAR(60) 
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_other_tag = 'CUSTOMER_EMAIL')
  COMMENT 'Customer''s contact phone number',
POINTS NUMBER(19,0) COMMENT 'Accumulated loyalty points balance',
_HASHVALUE VARCHAR(16777216),
METADATA_FILENAME VARCHAR COMMENT 'Source file name from Snowflake metadata'
);

CREATE OR REPLACE STREAM SILVER.STRM_CUSTOMER_LOYALTY_SILVER ON TABLE TELCO_NETWORK_OPTIMIZATION_PROD.SILVER.CUSTOMER_LOYALTY_STG APPEND_ONLY = TRUE;

CREATE OR REPLACE TABLE TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CUSTOMER_LOYALTY_ODS (
ID NUMBER(19,0) COMMENT 'Unique customer identifier in loyalty system',
FIRST_NAME VARCHAR(16777216)
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_other_tag = 'CUSTOMER_EMAIL')
  COMMENT 'Customer''s given name',
LAST_NAME VARCHAR(16777216) 
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_other_tag = 'CUSTOMER_EMAIL')
  COMMENT 'Customer''s family name',
EMAIL VARCHAR(16777216) 
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_email_tag = 'CUSTOMER_EMAIL')
  COMMENT 'Customer''s email address used for communication and account login',
GENDER VARCHAR(16777216) COMMENT 'Self-reported gender identity of the customer',
STATUS VARCHAR(16777216) COMMENT 'Loyalty tier/status assigned to the customer (e.g., Bronze, Silver, Gold, None)',
ADDRESS VARCHAR(16777216) 
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_other_tag = 'CUSTOMER_EMAIL')
  COMMENT 'Customer''s mailing address',
PHONE_NUMBER VARCHAR(60) 
  WITH TAG (TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.pii_other_tag = 'CUSTOMER_EMAIL')
  COMMENT 'Customer''s contact phone number',
POINTS NUMBER(19,0) COMMENT 'Accumulated loyalty points balance',
_HASHVALUE VARCHAR(16777216),
        CREATED_AT DATETIME,
        UPDATED_AT DATETIME
);


