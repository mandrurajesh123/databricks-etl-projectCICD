# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# DBTITLE 1,Install pytest
# MAGIC %pip install pytest
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

# DBTITLE 1,Define ETL functions for testing
# Define ETL functions from source notebooks
# (In a real project, convert these notebooks to .py files for proper imports)

def remove_duplicates(data):
    """Bronze layer: Remove duplicates"""
    return list(set(data))

def remove_nulls(data):
    """Silver layer: Remove nulls"""
    return [x for x in data if x is not None]

def calculate_total(data):
    """Gold layer: Calculate total"""
    return sum(data)

print("✅ ETL functions loaded for testing")

# COMMAND ----------

# DBTITLE 1,Test Bronze Layer
def test_remove_duplicates():
    data = [1, 1, 2, 3, 3]
    result = remove_duplicates(data)
    assert sorted(result) == [1, 2, 3]
    print("✅ Bronze test passed!")

test_remove_duplicates()

# COMMAND ----------

# DBTITLE 1,Test Silver Layer
def test_remove_nulls():
    data = [1, None, 2, None, 3]
    result = remove_nulls(data)
    assert result == [1, 2, 3]
    print("✅ Silver test passed!")

test_remove_nulls()

# COMMAND ----------

# DBTITLE 1,Test Gold Layer
def test_calculate_total():
    data = [10, 20, 30]
    result = calculate_total(data)
    assert result == 60
    print("✅ Gold test passed!")

test_calculate_total()

# COMMAND ----------

# DBTITLE 1,Run all tests with pytest
# Or use pytest to run all tests
import pytest
import sys

# Run pytest on the tests directory
exit_code = pytest.main([
    '/Workspace/Users/mandrurajesh89@gmail.com/databricks-etl-projectCICD/tests',
    '-v',
    '--tb=short'
])

if exit_code == 0:
    print("\n✅ All tests passed!")
else:
    print(f"\n❌ Tests failed with exit code: {exit_code}")

# COMMAND ----------

