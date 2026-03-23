from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.providers.amazon.aws.operators.lambda_function import LambdaInvokeFunctionOperator
from airflow.providers.amazon.aws.hooks.base_aws import AwsBaseHook
from datetime import datetime, timedelta
import json

# Default settings for all tasks in this DAG
default_args = {
    "owner": "you",
    "retries": 2,                          # retry twice if a task fails
    "retry_delay": timedelta(minutes=2),   # wait 2 mins between retries
    "email_on_failure": False,
}

with DAG(
    dag_id="weather_pipeline",
    default_args=default_args,
    description="Hourly weather pipeline: Lambda → S3 → dbt → Athena",
    schedule_interval="@hourly",
    start_date=datetime(2024, 1, 1),
    catchup=False,                         # don't backfill old runs
    tags=["weather", "data-engineering"],
) as dag:

    # ── Task 1 ──────────────────────────────────────────────────────────
    # Trigger your Lambda function
    # This replaces the CloudWatch schedule we set in Phase 4
    fetch_weather = LambdaInvokeFunctionOperator(
        task_id="fetch_weather_lambda",
        function_name="fetch-weather",     # must match your Lambda name exactly
        aws_conn_id="aws_default",
        invocation_type="RequestResponse", # wait for Lambda to finish
        payload=json.dumps({}),
    )

    # ── Task 2 ──────────────────────────────────────────────────────────
    # Run dbt staging model (cleans raw data)
    run_dbt_staging = BashOperator(
        task_id="run_dbt_staging",
        bash_command=(
            "cd /opt/airflow/dbt_project && "
            "dbt run --select stg_weather "
            "--project-dir /opt/airflow/dbt_project "
        ),
    )

    # ── Task 3 ──────────────────────────────────────────────────────────
    # Run dbt marts model (aggregates clean data)
    run_dbt_marts = BashOperator(
        task_id="run_dbt_marts",
        bash_command=(
            "cd /opt/airflow/dbt_project && "
            "dbt run --select daily_weather_summary "
            "--project-dir /opt/airflow/dbt_project "
        ),
    )

    # ── Task 4 ──────────────────────────────────────────────────────────
    # Simple check — verify rows exist in the final table
    def verify_data(**context):
        import time
        hook = AwsBaseHook(aws_conn_id="aws_default", client_type="athena")
        client = hook.get_conn()

        response = client.start_query_execution(
            QueryString="SELECT COUNT(*) FROM weather_db.daily_weather_summary",
            QueryExecutionContext={"Database": "weather_db"},
            ResultConfiguration={
                "OutputLocation": "s3://weather-pipeline-dixithc-2024/athena-results/"
            }
        )
        query_id = response["QueryExecutionId"]

        # Wait for Athena to finish
        while True:
            status = client.get_query_execution(QueryExecutionId=query_id)["QueryExecution"]["Status"]["State"]
            if status == "SUCCEEDED":
                break
            elif status == "FAILED":
                raise Exception("Athena verification query failed!")
            time.sleep(2)

        result = client.get_query_results(QueryExecutionId=query_id)
        count = int(result["ResultSet"]["Rows"][1]["Data"][0]["VarCharValue"])
        print(f"✅ daily_weather_summary has {count} rows")

        if count == 0:
            raise Exception("No rows in daily_weather_summary — something went wrong!")

    verify = PythonOperator(
        task_id="verify_final_table",
        python_callable=verify_data,
    )

    # ── Pipeline order ───────────────────────────────────────────────────
    # This single line defines the entire flow:
    # fetch → staging → marts → verify
    fetch_weather >> run_dbt_staging >> run_dbt_marts >> verify