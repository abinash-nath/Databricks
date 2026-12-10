# Databricks notebook source
#read from EDCDIC files to check ingestion mechanism 
#the file is present in this volume
#display the DF created

from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()

# Read binary file
binary = spark.read.format("binaryFile").load("/Volumes/workspace/default/employee_epcdic/input_files/employees_EBCDIC.dat")

#display(binary)

file_bytes = binary.select("content").first()["content"]
content = file_bytes.decode("cp037")

record_length = 37

records = [
    content[i:i+record_length]
    for i in range(0, len(content), record_length)
]

parsed = []

for r in records:
    parsed.append((
        int(r[0:6]),
        r[6:26].strip(),
        r[26:29].strip(),
        int(r[29:37])
    ))

employee_df = spark.createDataFrame(
    parsed,
    ["EMP_ID", "EMP_NAME", "EMP_DEPT", "EMP_SALARY"]
)

display(employee_df)
