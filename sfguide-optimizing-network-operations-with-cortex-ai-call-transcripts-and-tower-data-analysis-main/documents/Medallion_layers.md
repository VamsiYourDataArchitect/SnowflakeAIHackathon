# 🚀 Customer Sentiment Analytics Platform  
**Powered by Snowflake, Cortex AI & Streamlit**

---

## 📌 Overview

This project demonstrates an **end-to-end modern data platform** built on **Snowflake**, leveraging **medallion architecture**, **automated ingestion**, **incremental processing**, and **AI-driven analytics**.

The solution ingests raw data from multiple sources, processes it through curated data layers, and exposes analytics and AI insights through **Streamlit dashboards** and **Cortex-powered conversational agents** for **customer sentiment analysis** and **predictive insights**.

---

## 🏗️ Architecture Overview

The platform follows Snowflake best practices using a **Medallion Architecture**:


External Sources
↓
External Stages
↓
Bronze (Raw Tables)
↓ [Streams + Tasks]
Silver (Staging / ODS)
↓
Gold (Business & Analytics)
↓
Dynamic Tables & Views
↓
Streamlit Dashboards & Cortex AI


---

## 🥉 Bronze Layer – Raw Data

**Purpose:**  
Preserve source data exactly as received for traceability and reprocessing.

### Key Features
- Data loaded via **External Stages** (S3, local files, Snowflake Marketplace)
- Ingestion using `COPY INTO`
- Metadata captured (file name, load timestamp, source, row number)
- No transformations applied

### Characteristics
- Immutable raw data
- Audit-ready
- Not used directly for analytics or reporting

---

## 🥈 Silver Layer – Cleaned & Conformed Data

**Purpose:**  
Standardize and cleanse data for enterprise consumption.

### Processing
- Data moved incrementally from Bronze using **Streams**
- Batch processing orchestrated via **Snowflake Tasks**
- Deduplication, type casting, and normalization applied

### Outputs
- Cleaned staging tables
- ODS-style conformed entities (customers, tickets, towers, etc.)
- Trusted source for downstream analytics and machine learning

---

## 🥇 Gold Layer – Business & Analytics

**Purpose:**  
Deliver analytics-ready datasets optimized for performance and consumption.

### Features
- Business logic applied (KPIs, aggregates, derived metrics)
- Denormalized tables for fast querying
- Designed for BI, dashboards, and AI use cases

### Consumers
- Streamlit dashboards
- Cortex AI functions
- Cortex Analyst semantic model

---

## 🔄 Incremental Processing & Orchestration

- **Streams** track row-level changes from Bronze to Silver
- **Tasks** schedule batch transformations
- Fully automated incremental pipeline
- Optimized for minimal compute usage and low latency

---

## ⚡ Dynamic Tables & Views

### Dynamic Tables
- Automatically refresh Gold-layer datasets
- Incremental, dependency-aware updates
- Simplifies pipeline maintenance

### Views
- Secure, consumption-friendly schemas
- Expose only required columns and logic
- Optimized for Streamlit and AI access

---

## 🧠 AI & Analytics Layer (Snowflake Cortex)

### Semantic Model
- Built on curated Gold tables
- Enables natural-language analytics via **Cortex Analyst**

### Cortex Agent
Conversational chatbot supporting:
- Customer sentiment analysis
- Support ticket insights
- Trend exploration  
- Context-aware and data-driven responses

### Cortex AI Functions
- Embedded directly into Streamlit dashboards
- Predictive analysis and sentiment scoring
- Real-time insights with zero data movement

---

## 📊 Streamlit Application

The Streamlit application provides:
- Interactive dashboards
- Predictive analytics powered by Cortex
- Conversational AI interface for business users

---

## 🔐 Security & Governance

- Role-based access control (RBAC)
- Layer-specific schemas
- Views used to limit data exposure
- Metadata retained for auditing and lineage

---

## ✅ Key Highlights

- End-to-end Snowflake-native architecture
- Incremental, automated data pipelines
- Enterprise-grade medallion design
- Integrated AI with zero data movement
- Real-time analytics & conversational insights

---
