# Databricks notebook source
#load the excel present in databrick volume /Volumes/workspace/default/excel_files/multi_sheet/Customer_order_product.xlsx to a dataframe. this excel has 3 sheet named Customers, Orders and Products. I want to create 3 dataframe for each sheet

from pyspark.sql.functions import col

customer_df = (
    spark.read
    .format("excel")
    .option("headerRows", 1)
    .option("dataAddress", "Customers")
    .load("/Volumes/workspace/default/excel_files/multi_sheet/Customer_order_product.xlsx"))
#customer_df.display()
customer_df = customer_df.withColumn("file_name", col("_metadata.file_name"))
customer_df.display()

order_df = (
    spark.read.format("excel")
    .option("headerRows", 1)
    .option("dataAddress", "Orders")
    .load("/Volumes/workspace/default/excel_files/multi_sheet/Customer_order_product.xlsx"))
order_df.display()

product_df = (
    spark.read.format("excel")
    .option("headerRows", 1)
    .option("dataAddress", "Products")
    .load("/Volumes/workspace/default/excel_files/multi_sheet/Customer_order_product.xlsx"))
product_df.display()