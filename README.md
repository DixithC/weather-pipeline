# Weather Data Pipeline 🌦️

An end-to-end data engineering pipeline that ingests real-time weather data 
from OpenWeatherMap API, stores it in AWS S3, transforms it using dbt, 
and orchestrates everything with Apache Airflow.

## Architecture
```
OpenWeatherMap API → AWS Lambda (hourly) → S3 Data Lake
→ AWS Glue (catalog) → Athena (SQL) → dbt (transform) → Airflow (orchestrate)
```

## Tech Stack

| Layer | Tool | Purpose |
|---|---|---|
| Ingestion | AWS Lambda + Python | Fetches weather data every hour |
| Storage | AWS S3 | Raw data lake (partitioned by date/hour) |
| Catalog | AWS Glue Crawler | Auto-detects schema from S3 JSON files |
| Query | AWS Athena | Serverless SQL on S3 data |
| Transform | dbt Core | Staging + marts models, clean flat tables |
| Orchestration | Apache Airflow | Schedules and monitors the full pipeline |
| Language | Python 3.11 | Ingestion scripts, Airflow DAG, Lambda |

## Pipeline Flow

1. **Every hour**, Airflow triggers an AWS Lambda function
2. Lambda calls OpenWeatherMap API for 5 Indian cities
3. Raw JSON is saved to S3 partitioned as `raw/weather/YYYY/MM/DD/HH/city.json`
4. Glue Crawler keeps the data catalog up to date
5. dbt `stg_weather` model flattens nested JSON into clean columns
6. dbt `daily_weather_summary` model aggregates hourly data into daily stats
7. Airflow verifies row count in final table — alerts on failure

## Data Models

### stg_weather (view)
Flattens raw nested JSON into clean columns — temperature, humidity, 
wind speed, condition, coordinates, timestamps.

### daily_weather_summary (table)
One row per city per day with avg/max/min temperature, avg humidity, 
avg wind speed, peak weather condition, and total hourly readings.

## Cities Tracked
Mumbai, Delhi, Bengaluru, Chennai, Hyderabad

## How to Run Locally

### Prerequisites
- Python 3.8+
- Docker Desktop
- AWS account (free tier)
- OpenWeatherMap free API key

### Setup

**1. Clone the repo**
```bash
git clone https://github.com/YOUR_USERNAME/weather-pipeline.git
cd weather-pipeline
```

**2. Create virtual environment**
```bash
python -m venv venv
venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

**3. Set up environment variables**
```bash
cp .env.example .env
# Fill in your AWS keys and OpenWeather API key in .env
```

**4. Run ingestion script locally**
```bash
python ingestion/fetch_weather.py
```

**5. Start Airflow**
```bash
cd airflow_dags
docker compose up -d
# Open http://localhost:8080 (user: airflow / pass: airflow)
```

**6. Run dbt models**
```bash
cd dbt_project/weather_transforms
dbt run
```

## AWS Services + Cost
All services used are within AWS Free Tier:
- S3 — 5GB free storage
- Lambda — 1M free requests/month  
- Glue — 40 free DPU-hours/month
- Athena — 1TB free query scan/month

**Estimated monthly cost: $0**

## Key Concepts Demonstrated
- Data lake architecture (S3 partitioning by date/hour)
- Serverless compute (AWS Lambda)
- Data cataloging (AWS Glue)
- Serverless SQL analytics (Athena)
- Data modeling with dbt (staging + marts pattern)
- Pipeline orchestration with Airflow DAGs
- Infrastructure on AWS free tier
```

Save with `Ctrl + S`.

---

### Step F.2 — Create .env.example (so others can run your project)

In VS Code → right-click root folder → **New File** → name it `.env.example`.

Paste this — no real values, just the keys as placeholders:
```
AWS_ACCESS_KEY_ID=your_access_key_id_here
AWS_SECRET_ACCESS_KEY=your_secret_access_key_here
AWS_REGION=ap-south-1
S3_BUCKET=your-bucket-name-here
OPENWEATHER_API_KEY=your_openweather_api_key_here
```

Save with `Ctrl + S`. This file is safe to push to GitHub — it has no real secrets.

---

### Step F.3 — Create requirements.txt

In VS Code → open `requirements.txt` in the root folder → paste:
```
boto3==1.34.0
requests==2.31.0
python-dotenv==1.0.0
dbt-athena-community==1.7.1
apache-airflow==2.8.1
apache-airflow-providers-amazon==8.14.0
awscli==1.32.0