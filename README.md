# RiskShield-Analytics: Credit Risk Data Engineering Platform

This project provides an end-to-end automated environment for managing and analyzing credit risk. It is designed to automate the entire data lifecycle—from raw data generation to advanced analytical insights—enabling precise, data-driven credit decision-making.

## 📊 Analytical Dashboards (Business Insights)
These dashboards are the final output of our data pipeline, providing a holistic view of portfolio performance:

![Portfolio Overview](Portfolio%20Overview.PNG)
* **Portfolio Overview**: Summarizes the credit portfolio, including total Exposure at Default (EAD) and product distribution.

![Credit Scoring & Quality](Credit%20Scoring%20&%20Quality.PNG)
* **Credit Scoring & Quality**: Correlates I-Score ratings with risk metrics such as the PAR 90 Plus Ratio.

![Delinquency & Collections](Delinquency%20&%20Collections.PNG)
* **Delinquency & Collections**: Tracks Days Past Due (DPD) and analyzes temporal default rates, a critical tool for effective collection management.

## 🏗️ Data Architecture & Modeling
The data architecture is engineered for operational efficiency and high-performance querying:

![OLTP Schema](OLTP-schema.PNG)
* **OLTP-schema**: A normalized design ensuring transactional data integrity and precise relationship management.

![OLAP Schema](OLAP-schema.PNG)
* **OLAP-schema**: A Star Schema design architected specifically for Data Warehousing (DWH), enabling high-speed BI reporting.

## ⚙️ Orchestration & Pipeline
![Airflow DAGs](air-flow-dags.png)
* **Airflow Pipeline**: Orchestrates an automated data flow: Data Generation → Data Cleaning → OLTP Loading → OLAP Loading.

## 🚀 Technical Stack
- **Languages:** Python (Pandas, NumPy).
- **Orchestration:** Apache Airflow.
- **Database:** PostgreSQL (Transactional & Analytical storage).
- **Infrastructure:** Docker.
