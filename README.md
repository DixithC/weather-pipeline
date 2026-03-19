# Weather Data Pipeline

A data engineering project that ingests real weather data into AWS.

## Architecture
OpenWeatherMap API → AWS Lambda (hourly) → S3 Data Lake → Glue Catalog → Athena SQL

## AWS Services Used
- S3 — raw data storage (data lake)
- Lambda — serverless ingestion, runs every hour
- Glue — auto-catalogues S3 data schema
- Athena — SQL queries on S3 data

## Tech Stack
- Python 3.11, boto3, requests
- AWS Free Tier only

## Phases
- [x] Phase 1 — Local setup
- [x] Phase 2 — AWS account + S3
- [x] Phase 3 — OpenWeather API + Python ingestion script
- [x] Phase 4 — Lambda + hourly schedule
- [x] Phase 5 — Glue Crawler + Athena SQL
- [ ] Phase 6 — dbt transformations
- [ ] Phase 7 — Airflow orchestration