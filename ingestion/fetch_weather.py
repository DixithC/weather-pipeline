import requests
import boto3
import json
import os
from datetime import datetime
from dotenv import load_dotenv

#Load all variables from your .env file
load_dotenv()

#Read config from .env
API_KEY = os.getenv("OPENWEATHER_API_KEY")
BUCKET = os.getenv("S3_BUCKET")
REGION = os.getenv("AWS_REGION")

#Cities we want weather data for
CITIES = ["Mumbai","Delhi","Bengaluru","Chennai","Hyderabad"]

def fetch_and_upload():
    #Connect to S3
    s3 = boto3.client("s3",region_name=REGION)

    #Today's date for folder partitioning
    today = datetime.utcnow().strftime("%Y/%m/%d")
    hour = datetime.utcnow().strftime("%H")

    for city in CITIES:
        print(f"Fetching weather for {city}...")

        #Call the OpenWeatherMap API
        url = (f"https://api.openweathermap.org/data/2.5/weather"
            f"?q={city}&appid={API_KEY}&units=metric")
        response = requests.get(url)

        if response.status_code != 200:
            print(f"Error for {city} {response.status_code}-{response.text}")
            continue

        data = response.json()

        #Add our own timestamp so we know exactly when we fetched it
        data["fetched_at"] = datetime.utcnow().isoformat()

        #Build the S3 path - partitoned by date and hour
        #This is a data engineering best practice called "partition pruning"
        s3_key = f"raw/weather/{today}/{hour}/{city.lower()}.json"

        #Upload to S3
        s3.put_object(
            Bucket = BUCKET,
            Key = s3_key,
            Body = json.dumps(data),
            ContentType="application/json"
        )

        print(f" Saved to S3 ://{BUCKET}/{s3_key}")
    
    print("\nAll Cities are done!")

#Run it
if __name__ == "__main__":
    fetch_and_upload()