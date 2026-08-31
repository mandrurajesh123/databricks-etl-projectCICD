# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# DBTITLE 1,Job Execution Order - ETL Project
# MAGIC %md
# MAGIC # 📋 Job Execution Order - ETL Project CI/CD
# MAGIC
# MAGIC This document defines the correct execution order for all jobs in the ETL project.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## 🎯 Standard Execution Flow
# MAGIC
# MAGIC ### ✅ Testing Phase (Run Before Any ETL Processing)
# MAGIC
# MAGIC **Step 1: Unit Tests** 🧪
# MAGIC - **Job**: [ETL Project - Unit Tests](#job-541738960583393)
# MAGIC - **Job ID**: `541738960583393`
# MAGIC - **Purpose**: Validates individual functions (bronze, silver, gold)
# MAGIC - **Duration**: ~1-2 minutes
# MAGIC - **Must Pass Before**: Integration tests
# MAGIC
# MAGIC **Step 2: Integration Tests** 🔌
# MAGIC - **Job**: [ETL Project - Integration Tests](#job-625975914209241)
# MAGIC - **Job ID**: `625975914209241`
# MAGIC - **Purpose**: Validates DataFrame operations end-to-end
# MAGIC - **Duration**: ~2-3 minutes
# MAGIC - **Must Pass Before**: ETL pipeline execution
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🏭 ETL Processing Phase
# MAGIC
# MAGIC **Step 3: Bronze Layer**
# MAGIC - Process raw data ingestion
# MAGIC - Remove duplicates
# MAGIC - Timestamp raw data
# MAGIC
# MAGIC **Step 4: Silver Layer**
# MAGIC - Clean data (remove nulls)
# MAGIC - Apply transformations
# MAGIC - Enforce schema
# MAGIC
# MAGIC **Step 5: Gold Layer**
# MAGIC - Business aggregations
# MAGIC - Analytics-ready tables
# MAGIC - Calculate metrics
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## 🚀 Quick Commands
# MAGIC
# MAGIC ### Run Full Test Suite
# MAGIC ```python
# MAGIC from databricks.sdk import WorkspaceClient
# MAGIC w = WorkspaceClient()
# MAGIC
# MAGIC # 1. Unit tests
# MAGIC print("🧪 Running unit tests...")
# MAGIC unit_run = w.jobs.run_now(job_id=541738960583393)
# MAGIC
# MAGIC # 2. Integration tests
# MAGIC print("🔌 Running integration tests...")
# MAGIC integration_run = w.jobs.run_now(job_id=625975914209241)
# MAGIC
# MAGIC print(f"\n✅ Tests triggered!")
# MAGIC print(f"Unit Tests Run: {unit_run.run_id}")
# MAGIC print(f"Integration Tests Run: {integration_run.run_id}")
# MAGIC ```
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## ⚠️ Important Rules
# MAGIC
# MAGIC 1. **Never skip tests** in production deployments
# MAGIC 2. **Wait for tests to pass** before running ETL pipelines
# MAGIC 3. **Check notifications** for test results
# MAGIC 4. **Stop pipeline** if any test fails
# MAGIC 5. **Review logs** before re-running failed jobs
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## 📊 Job Dependencies
# MAGIC
# MAGIC ```
# MAGIC ┌─────────────────────┐
# MAGIC │   Unit Tests        │
# MAGIC │   (Job: 541738...)  │
# MAGIC └──────────┬──────────┘
# MAGIC            │ MUST PASS
# MAGIC            ▼
# MAGIC ┌─────────────────────┐
# MAGIC │ Integration Tests   │
# MAGIC │   (Job: 625975...)  │
# MAGIC └──────────┬──────────┘
# MAGIC            │ MUST PASS
# MAGIC            ▼
# MAGIC ┌─────────────────────┐
# MAGIC │   Bronze Layer      │
# MAGIC │   [Add Job ID]      │
# MAGIC └──────────┬──────────┘
# MAGIC            │
# MAGIC            ▼
# MAGIC ┌─────────────────────┐
# MAGIC │   Silver Layer      │
# MAGIC │   [Add Job ID]      │
# MAGIC └──────────┬──────────┘
# MAGIC            │
# MAGIC            ▼
# MAGIC ┌─────────────────────┐
# MAGIC │   Gold Layer        │
# MAGIC │   [Add Job ID]      │
# MAGIC └─────────────────────┘
# MAGIC ```

# COMMAND ----------

# DBTITLE 1,Execute Tests Sequentially
from databricks.sdk import WorkspaceClient
import time

w = WorkspaceClient()

def wait_for_job_completion(run_id, job_name):
    """Wait for a job to complete and return status"""
    print(f"⏳ Waiting for {job_name} to complete...")
    
    while True:
        run = w.jobs.get_run(run_id=run_id)
        state = run.state.life_cycle_state.value
        
        if state in ["TERMINATED", "SKIPPED", "INTERNAL_ERROR"]:
            result_state = run.state.result_state.value if run.state.result_state else "UNKNOWN"
            print(f"✅ {job_name} completed: {result_state}")
            return result_state == "SUCCESS"
        
        print(f"   Status: {state}")
        time.sleep(10)

# Execute tests in order
print("🚀 Starting CI/CD Test Pipeline")
print("=" * 50)

# Step 1: Unit Tests
print("\n📍 Step 1: Unit Tests")
unit_run = w.jobs.run_now(job_id=541738960583393)
unit_success = wait_for_job_completion(unit_run.run_id, "Unit Tests")

if not unit_success:
    print("\n❌ Unit tests failed! Stopping pipeline.")
    dbutils.notebook.exit("Unit tests failed")

# Step 2: Integration Tests
print("\n📍 Step 2: Integration Tests")
integration_run = w.jobs.run_now(job_id=625975914209241)
integration_success = wait_for_job_completion(integration_run.run_id, "Integration Tests")

if not integration_success:
    print("\n❌ Integration tests failed! Stopping pipeline.")
    dbutils.notebook.exit("Integration tests failed")

print("\n" + "="*50)
print("✅ ALL TESTS PASSED! Ready for ETL execution.")
print("="*50)

# COMMAND ----------

# DBTITLE 1,Check Job Status
from databricks.sdk import WorkspaceClient
from datetime import datetime, timedelta

w = WorkspaceClient()

def get_recent_runs(job_id, job_name, hours=24):
    """Get recent runs for a job"""
    runs = list(w.jobs.list_runs(job_id=job_id, limit=10))
    
    print(f"\n📊 {job_name} (Job ID: {job_id})")
    print("-" * 60)
    
    if not runs:
        print("   No runs found")
        return
    
    for run in runs[:5]:  # Show last 5 runs
        start_time = datetime.fromtimestamp(run.start_time / 1000)
        status = run.state.result_state.value if run.state.result_state else "RUNNING"
        duration = (run.end_time - run.start_time) / 1000 if run.end_time else 0
        
        emoji = "✅" if status == "SUCCESS" else "❌" if status == "FAILED" else "⏳"
        
        print(f"   {emoji} Run {run.run_id}")
        print(f"      Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"      Status: {status}")
        print(f"      Duration: {duration:.0f}s\n")

# Check status of all test jobs
print("🔍 Recent Job Runs")
print("=" * 60)

get_recent_runs(541738960583393, "ETL Project - Unit Tests")
get_recent_runs(625975914209241, "ETL Project - Integration Tests")

# COMMAND ----------

# DBTITLE 1,Update This Document
# MAGIC %md
# MAGIC ## 📝 How to Update This Document
# MAGIC
# MAGIC When you add new ETL jobs to your pipeline:
# MAGIC
# MAGIC 1. **Add Bronze/Silver/Gold Job IDs** in the dependency diagram above
# MAGIC 2. **Update Step 3-5** with actual job IDs and names
# MAGIC 3. **Add new jobs** to the execution scripts
# MAGIC 4. **Update notifications** to include new jobs
# MAGIC
# MAGIC ### Template for New Jobs:
# MAGIC
# MAGIC ```markdown
# MAGIC **Step X: [Job Name]**
# MAGIC - **Job**: [Job Name](#job-YOUR_JOB_ID)
# MAGIC - **Job ID**: `YOUR_JOB_ID`
# MAGIC - **Purpose**: Brief description
# MAGIC - **Duration**: Estimated time
# MAGIC - **Depends On**: Previous job that must complete first
# MAGIC ```
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## 🔗 Quick Links
# MAGIC
# MAGIC * [ETL Project - Unit Tests](#job-541738960583393)
# MAGIC * [ETL Project - Integration Tests](#job-625975914209241)
# MAGIC * [CI/CD Setup Guide](#notebook-3187674614351691)
# MAGIC * [Test Notebooks - run_tests](#notebook-1087963857345050)
# MAGIC * [Test Notebooks - integration_tests](#notebook-1087963857345051)

# COMMAND ----------

