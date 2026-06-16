import sys
import os
import subprocess
from prefect import flow, task
from prefect.client.schemas.schedules import IntervalSchedule
from datetime import timedelta

@task(retries=2, retry_delay_seconds=30)
def run_api_ingestion():
    """Task 1: Fire up your existing Python script to fetch fresh HN data"""
    print("Starting Hacker News API Data Ingestion...")
    
    script_path = "ingest_hn.py" 
    venv_python = sys.executable 
    
    print(f"Using python interpreter: {venv_python}")
    
    result = subprocess.run([venv_python, script_path], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"Ingestion Failed: {result.stderr}")
        raise RuntimeError("API Ingestion script crashed.")
        
    print("Raw Data successfully streamed to SQL Server staging!")
    return True

@task
def run_dbt_transformations():
    """Task 2: Trigger dbt compilation and execute your Star Schema models"""
    print("Triggering dbt Transformation Engine...")
    
    dbt_directory = "hn_transformations"
    run_result = subprocess.run(["dbt", "run", "--threads", "1"], cwd=dbt_directory, capture_output=True, text=True)
    print(run_result.stdout)
    
    if run_result.returncode != 0:
        print(f"dbt run failed: {run_result.stderr}")
        raise RuntimeError("dbt run failed.")
        
    print("Running dbt historical snapshots...")
    snapshot_result = subprocess.run(["dbt", "snapshot"], cwd=dbt_directory, capture_output=True, text=True)
    print(snapshot_result.stdout)
    
    print("Data Warehouse successfully updated!")

@flow(name="Hacker-News-Data-Pipeline")
def main_pipeline():
    """The Master Flow managing task sequence dependency"""
    ingestion_success = run_api_ingestion()
    
    if ingestion_success:
        run_dbt_transformations()

if __name__ == "__main__":
    ten_minute_schedule = IntervalSchedule(interval=timedelta(minutes=10))
    
    print("Registering pipeline loop with Prefect server...")
    main_pipeline.serve(
        name="10-Min-Micro-Batch-Sync",
        schedule=ten_minute_schedule
    )