# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# DBTITLE 1,Setup - Create test data
from pyspark.sql import SparkSession
from pyspark.sql.functions import col

# Create test DataFrame with duplicates
test_data_bronze = [
    (1, "Alice", "2024-01-01"),
    (1, "Alice", "2024-01-01"),  # duplicate
    (2, "Bob", "2024-01-02"),
    (3, "Charlie", "2024-01-03"),
    (3, "Charlie", "2024-01-03")  # duplicate
]

df_bronze = spark.createDataFrame(test_data_bronze, ["id", "name", "date"])
print("Bronze layer test data:")
df_bronze.show()

# COMMAND ----------

# DBTITLE 1,Test Bronze - Remove duplicates
# Test removing duplicates
df_bronze_clean = df_bronze.dropDuplicates()

print(f"Original count: {df_bronze.count()}")
print(f"After deduplication: {df_bronze_clean.count()}")

assert df_bronze_clean.count() == 3, "Bronze deduplication failed!"
print("✅ Bronze layer test passed!")

# COMMAND ----------

# DBTITLE 1,Test Silver - Remove nulls
# Create test data with nulls
test_data_silver = [
    (1, "Alice", 100),
    (2, None, 200),  # null name
    (3, "Charlie", None),  # null value
    (4, "David", 400)
]

df_silver = spark.createDataFrame(test_data_silver, ["id", "name", "value"])
print("Silver layer test data:")
df_silver.show()

# Remove rows with any null values
df_silver_clean = df_silver.na.drop()

print(f"After removing nulls: {df_silver_clean.count()}")
assert df_silver_clean.count() == 2, "Silver null removal failed!"
print("✅ Silver layer test passed!")

# COMMAND ----------

# DBTITLE 1,Test Gold - Calculate aggregations
# Test aggregations
test_data_gold = [
    ("Product A", 100),
    ("Product A", 150),
    ("Product B", 200),
    ("Product B", 300)
]

df_gold = spark.createDataFrame(test_data_gold, ["product", "amount"])
print("Gold layer test data:")
df_gold.show()

# Calculate totals by product
df_gold_aggregated = df_gold.groupBy("product").sum("amount")
print("Aggregated results:")
df_gold_aggregated.show()

# Verify totals
product_a_total = df_gold_aggregated.filter(col("product") == "Product A").select("sum(amount)").first()[0]
product_b_total = df_gold_aggregated.filter(col("product") == "Product B").select("sum(amount)").first()[0]

assert product_a_total == 250, f"Product A total should be 250, got {product_a_total}"
assert product_b_total == 500, f"Product B total should be 500, got {product_b_total}"
print("✅ Gold layer test passed!")

# COMMAND ----------

# DBTITLE 1,All tests summary
print("="*50)
print("✅ ALL INTEGRATION TESTS PASSED!")
print("="*50)
print("\nTested layers:")
print("  • Bronze: Deduplication")
print("  • Silver: Null handling")
print("  • Gold: Aggregations")

# COMMAND ----------

