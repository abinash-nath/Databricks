# Databricks notebook source
#load the excel present in databrick volume /Volumes/workspace/default/excel_files/single_sheet/Employee.xlsx to a dataframe

employee_df = (spark.read
  .option("headerRows", 1)
  .excel("/Volumes/workspace/default/excel_files/single_sheet/Employee.xlsx"))
display(employee_df)