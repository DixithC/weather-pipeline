import requests
import boto3
import json
import os
from datetime import datetime

# In Lambda, environment variables come from Lambda config (not .env file)
API_KEY = os.environ["OPENWEATHER_API_KEY"]
BUCKET  = os.environ["S3_BUCKET"]
REGION  = os.environ["AWS_REGION"]

CITIES = ["Mumbai", "Delhi", "Bengaluru", "Chennai", "Hyderabad"]

def handler(event, context):
    """
    Lambda calls this function automatically.
    'event' and 'context' are required by Lambda — we don't use them here.
    """
    s3 = boto3.client("s3", region_name=REGION)

    today = datetime.utcnow().strftime("%Y/%m/%d")
    hour  = datetime.utcnow().strftime("%H")

    results = []

    for city in CITIES:
        print(f"Fetching weather for {city}...")

        url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?q={city}&appid={API_KEY}&units=metric"
        )
        response = requests.get(url)

        if response.status_code != 200:
            print(f"ERROR for {city}: {response.status_code}")
            continue

        data = response.json()
        data["fetched_at"] = datetime.utcnow().isoformat()

        s3_key = f"raw/weather/{today}/{hour}/{city.lower()}.json"

        s3.put_object(
            Bucket=BUCKET,
            Key=s3_key,
            Body=json.dumps(data),
            ContentType="application/json"
        )

        print(f"Saved: s3://{BUCKET}/{s3_key}")
        results.append({"city": city, "status": "ok", "key": s3_key})

    return {
        "statusCode": 200,
        "body": json.dumps(results)
    }