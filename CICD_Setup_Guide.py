# Databricks notebook source
# DBTITLE 1,CI/CD Setup Overview
# MAGIC %md
# MAGIC # CI/CD Setup Guide for ETL Project
# MAGIC
# MAGIC This guide explains the complete CI/CD setup for your `databricks-etl-projectCICD` project.
# MAGIC
# MAGIC ## ✅ What's Already Set Up
# MAGIC
# MAGIC 1. **Automated Test Jobs** (Running Daily)
# MAGIC    - [ETL Project - Unit Tests](#job-541738960583393) - Tests individual functions
# MAGIC    - [ETL Project - Integration Tests](#job-625975914209241) - Tests with DataFrames
# MAGIC
# MAGIC 2. **Test Notebooks**
# MAGIC    - `run_tests` - Unit tests for bronze/silver/gold layers
# MAGIC    - `integration_tests` - End-to-end DataFrame tests
# MAGIC
# MAGIC ## 🔄 CI/CD Workflow Options
# MAGIC
# MAGIC ### Option 1: Databricks Jobs (Current Setup)
# MAGIC **Pros**: Simple, native to Databricks
# MAGIC **Cons**: Manual trigger or scheduled only
# MAGIC
# MAGIC ### Option 2: Git-Triggered (Recommended for Production)
# MAGIC Integrate with GitHub/GitLab to run tests on every commit/PR
# MAGIC
# MAGIC ### Option 3: GitHub Actions (Most Complete)
# MAGIC Full CI/CD pipeline with build, test, and deploy stages

# COMMAND ----------

# DBTITLE 1,View and Manage Jobs
# View your CI/CD jobs programmatically
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

# List jobs in this project
jobs = w.jobs.list(name="ETL Project")

print("🔧 CI/CD Jobs:")
print("=" * 50)
for job in jobs:
    print(f"\n📋 {job.settings.name}")
    print(f"   Job ID: {job.job_id}")
    print(f"   Schedule: Daily")
    print(f"   URL: https://{w.config.host}/jobs/{job.job_id}")

# COMMAND ----------

# DBTITLE 1,Run Tests Manually
# Trigger test jobs manually (e.g., before deployment)
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

# Run unit tests
print("🚀 Triggering unit tests...")
unit_test_run = w.jobs.run_now(job_id=541738960583393)
print(f"   Run ID: {unit_test_run.run_id}")
print(f"   URL: https://{w.config.host}/jobs/541738960583393/runs/{unit_test_run.run_id}")

# Run integration tests
print("\n🚀 Triggering integration tests...")
integration_test_run = w.jobs.run_now(job_id=625975914209241)
print(f"   Run ID: {integration_test_run.run_id}")
print(f"   URL: https://{w.config.host}/jobs/625975914209241/runs/{integration_test_run.run_id}")

print("\n✅ Tests triggered! Check the URLs above for results.")

# COMMAND ----------

# DBTITLE 1,GitHub Actions CI/CD Setup
# MAGIC %md
# MAGIC ## GitHub Actions Integration
# MAGIC
# MAGIC To run tests automatically on every Git push:
# MAGIC
# MAGIC ### 1. Create `.github/workflows/ci.yml`
# MAGIC
# MAGIC ```yaml
# MAGIC name: CI/CD Pipeline
# MAGIC
# MAGIC on:
# MAGIC   push:
# MAGIC     branches: [main, develop]
# MAGIC   pull_request:
# MAGIC     branches: [main]
# MAGIC
# MAGIC jobs:
# MAGIC   test:
# MAGIC     runs-on: ubuntu-latest
# MAGIC     steps:
# MAGIC       - uses: actions/checkout@v3
# MAGIC       
# MAGIC       - name: Set up Python
# MAGIC         uses: actions/setup-python@v4
# MAGIC         with:
# MAGIC           python-version: '3.10'
# MAGIC       
# MAGIC       - name: Install dependencies
# MAGIC         run: |
# MAGIC           pip install databricks-cli databricks-sdk
# MAGIC       
# MAGIC       - name: Run Databricks Tests
# MAGIC         env:
# MAGIC           DATABRICKS_HOST: ${{ secrets.DATABRICKS_HOST }}
# MAGIC           DATABRICKS_TOKEN: ${{ secrets.DATABRICKS_TOKEN }}
# MAGIC         run: |
# MAGIC           # Trigger test jobs
# MAGIC           databricks jobs run-now --job-id 541738960583393
# MAGIC           databricks jobs run-now --job-id 625975914209241
# MAGIC ```
# MAGIC
# MAGIC ### 2. Add GitHub Secrets
# MAGIC - Go to your repo → Settings → Secrets
# MAGIC - Add:
# MAGIC   - `DATABRICKS_HOST`: Your workspace URL
# MAGIC   - `DATABRICKS_TOKEN`: Personal access token

# COMMAND ----------

# DBTITLE 1,Git Commit Trigger Setup
# MAGIC %md
# MAGIC ## Git-Triggered Jobs (Native Databricks)
# MAGIC
# MAGIC If your project is in a Databricks Git folder (Repos), you can configure jobs to run on commits:
# MAGIC
# MAGIC ### Steps:
# MAGIC 1. **Convert to Git Folder**
# MAGIC    - Repos → Add Repo → Link to GitHub/GitLab
# MAGIC    - Clone your project code
# MAGIC
# MAGIC 2. **Configure Job Trigger**
# MAGIC    - Go to [ETL Project - Unit Tests](#job-541738960583393)
# MAGIC    - Edit → Trigger → Add Git trigger
# MAGIC    - Select: Run on push to `main` branch
# MAGIC
# MAGIC 3. **Benefits**:
# MAGIC    - ✅ No external CI tool needed
# MAGIC    - ✅ Native Databricks integration
# MAGIC    - ✅ Automatic test runs on commit
# MAGIC
# MAGIC ### Configure via API:
# MAGIC ```python
# MAGIC from databricks.sdk import WorkspaceClient
# MAGIC
# MAGIC w = WorkspaceClient()
# MAGIC
# MAGIC w.jobs.update(
# MAGIC     job_id=541738960583393,
# MAGIC     new_settings={
# MAGIC         "git_source": {
# MAGIC             "git_url": "https://github.com/your-repo/databricks-etl-projectCICD",
# MAGIC             "git_branch": "main",
# MAGIC             "git_provider": "gitHub"
# MAGIC         },
# MAGIC         "trigger": {
# MAGIC             "file_arrival": None,
# MAGIC             "pause_status": "UNPAUSED"
# MAGIC         }
# MAGIC     }
# MAGIC )
# MAGIC ```

# COMMAND ----------

# DBTITLE 1,Monitoring and Notifications
# MAGIC %md
# MAGIC ## Add Notifications to Jobs
# MAGIC
# MAGIC ### Email Alerts on Test Failure
# MAGIC
# MAGIC 1. **Via UI**:
# MAGIC    - Open job → Edit → Notifications
# MAGIC    - Add email for: On Failure, On Success
# MAGIC
# MAGIC 2. **Via API**:
# MAGIC ```python
# MAGIC from databricks.sdk import WorkspaceClient
# MAGIC from databricks.sdk.service.jobs import JobEmailNotifications
# MAGIC
# MAGIC w = WorkspaceClient()
# MAGIC
# MAGIC w.jobs.update(
# MAGIC     job_id=541738960583393,
# MAGIC     new_settings={
# MAGIC         "email_notifications": {
# MAGIC             "on_failure": ["your-email@example.com"],
# MAGIC             "on_success": ["team@example.com"]
# MAGIC         }
# MAGIC     }
# MAGIC )
# MAGIC ```
# MAGIC
# MAGIC ### Slack Integration
# MAGIC - Use webhooks for Slack notifications
# MAGIC - Add to job tasks or use Databricks alerts

# COMMAND ----------

# DBTITLE 1,Best Practices
# MAGIC %md
# MAGIC ## CI/CD Best Practices
# MAGIC
# MAGIC ### 1. Test Pyramid
# MAGIC - ✅ **Unit Tests** (fast, many) - Test functions in isolation
# MAGIC - ✅ **Integration Tests** (medium, some) - Test with DataFrames
# MAGIC - 🔲 **E2E Tests** (slow, few) - Test full pipeline
# MAGIC
# MAGIC ### 2. Branching Strategy
# MAGIC ```
# MAGIC main (production)
# MAGIC   ↑
# MAGIC develop (staging)
# MAGIC   ↑
# MAGIC feature/your-feature (dev)
# MAGIC ```
# MAGIC
# MAGIC ### 3. Environments
# MAGIC - **Dev**: Smaller data, faster iteration
# MAGIC - **Staging**: Production-like, full testing
# MAGIC - **Production**: Validated code only
# MAGIC
# MAGIC ### 4. Quality Gates
# MAGIC - All tests must pass before merge
# MAGIC - Code review required
# MAGIC - Linting/formatting checks (black, flake8)
# MAGIC
# MAGIC ### 5. Rollback Strategy
# MAGIC - Tag releases in Git
# MAGIC - Keep previous version deployable
# MAGIC - Monitor job runs for failures

# COMMAND ----------

# DBTITLE 1,Next Steps
# MAGIC %md
# MAGIC ## 🎯 Next Steps
# MAGIC
# MAGIC ### Immediate Actions:
# MAGIC 1. ✅ **Test your jobs manually** ✅ COMPLETED
# MAGIC    - Ran sequential tests successfully
# MAGIC    - All tests passed (Unit + Integration)
# MAGIC
# MAGIC 2. ✅ **Add email notifications** ✅ COMPLETED
# MAGIC    - Configured for both test jobs
# MAGIC    - Email: mandrurajesh89@gmail.com
# MAGIC    - Alerts on success AND failure
# MAGIC
# MAGIC 3. ✅ **Git integration** ✅ COMPLETED
# MAGIC    - Pushed to GitHub: https://github.com/mandrurajesh123/databricks-etl-projectCICD
# MAGIC    - Branch: Firstfeaturebranch
# MAGIC    - All CI/CD files committed
# MAGIC
# MAGIC 4. 🔲 **Convert notebooks to Python files**
# MAGIC    - Better for version control
# MAGIC    - Proper imports and testing
# MAGIC    - Easier local development
# MAGIC
# MAGIC ### For Production:
# MAGIC 1. 🔲 **Set up GitHub Actions**
# MAGIC    - Use the workflow template in Cell 4
# MAGIC    - Add Databricks secrets to GitHub
# MAGIC    - Enable automatic test runs on push
# MAGIC
# MAGIC 2. 🔲 **Add more test coverage**
# MAGIC    - Edge cases
# MAGIC    - Error handling
# MAGIC    - Data quality checks
# MAGIC    - Performance tests
# MAGIC
# MAGIC 3. 🔲 **Create deployment pipeline**
# MAGIC    - Dev → Staging → Production
# MAGIC    - Automated promotion on success
# MAGIC    - Blue/green deployment strategy
# MAGIC
# MAGIC ### Resources:
# MAGIC - [Databricks CI/CD Docs](https://docs.databricks.com/dev-tools/ci-cd/ci-cd-best-practices.html)
# MAGIC - [GitHub Actions with Databricks](https://docs.databricks.com/dev-tools/ci-cd/ci-cd-github.html)
# MAGIC - [ETL Project - Unit Tests](#job-541738960583393)
# MAGIC - [ETL Project - Integration Tests](#job-625975914209241)

# COMMAND ----------

