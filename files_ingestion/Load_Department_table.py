# Databricks notebook source
#write a script to read from volumne "/Volumes/workspace/default/dept/input_file/department.csv" and load to department table
department_df = (
    spark.read
    .option("header", "true")
    .option("inferSchema", "true")
    .csv("/Volumes/workspace/default/dept/input_file/department.csv")
    .write
    .format("delta")
    .mode("overwrite")
    .saveAsTable("department")
)

