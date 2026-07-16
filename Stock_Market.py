# Databricks notebook source
# MAGIC %pip install yfinance

# COMMAND ----------

import yfinance as yf

ticker = "AAPL"
data = yf.download(ticker, start="2024-01-01", end="2024-06-01")

data.columns = [col[0] if isinstance(col, tuple) else col for col in data.columns]

df = spark.createDataFrame(data.reset_index())
df.write.mode("overwrite").saveAsTable("stock_prices")

data.head()

# COMMAND ----------

new_data = yf.download(ticker, start="2024-05-25", end="2024-07-01")
new_data.columns = [col[0] if isinstance(col,tuple) else col for col in new_data.columns]
new_data = new_data.reset_index()
new_df = spark.createDataFrame(new_data)
new_df.createOrReplaceTempView("new_stock_data")

new_df.printSchema()

# COMMAND ----------

result = spark.sql("""
          MERGE INTO stock_prices AS target
          USING new_stock_data AS source 
          ON target.Date = source.Date
          WHEN MATCHED THEN 
          UPDATE SET * 
          WHEN NOT MATCHED THEN 
          INSERT * 
          """
)
result.show()

# COMMAND ----------

spark.table("stock_prices").count() 

# COMMAND ----------

spark.sql("SELECT Date, Close FROM stock_prices WHERE Date = '2024-06-17'").show()


# COMMAND ----------

