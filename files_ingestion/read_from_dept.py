# Databricks notebook source
# Read the employee and department tables

employee_df = spark.read.table("workspace.default.employees")
department_df = spark.read.table("workspace.default.department")

# Preview the data
display(employee_df)
display(department_df)

# Optional: join employees with their departments
joined_df = employee_df.join(
    department_df,
    employee_df["EmployeeID"] == department_df["EmployeeID"],
    "left",
)
display(joined_df)