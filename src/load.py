# Databricks notebook source
import csv
from pyspark.sql import functions as F, types as T
from rules import headers, destination, weight

dbutils.widgets.text("env", "dev")
dbutils.widgets.text("revision", "local")
schema = destination(dbutils.widgets.get("env"))
revision = dbutils.widgets.get("revision")
path = "/Volumes/databricksmaster/bronze/raw_files/Sales.csv"

# Small snapshot only. Validate the entire file before any writes.
with open(path, encoding="utf-8-sig", newline="") as stream:
    reader = csv.reader(stream, strict=True)
    names = headers(next(reader, []))
    raw = list(reader)
if not raw or any(len(row) != len(names) for row in raw):
    raise ValueError("Empty snapshot or inconsistent row width")

idx = names.index("item_weight")
clean = []
for i, row in enumerate(raw, start=1):
    values = [x.strip() or None for x in row]
    try:
        values[idx] = weight(values[idx])
    except ValueError as exc:
        raise ValueError(f"Invalid weight in data record {i}") from exc
    clean.append(values)

def frame(rows, typed):
    fields = [T.StructField(n, T.DecimalType(18, 6) if typed and n == "item_weight"
                            else T.StringType(), True) for n in names]
    return (spark.createDataFrame(rows, T.StructType(fields))
            .withColumn("_revision", F.lit(revision))
            .withColumn("_source_file", F.lit(path))
            .withColumn("_loaded_at", F.current_timestamp()))

bronze = frame(raw, False)
silver = frame(clean, True)
gold = silver.agg(F.count("*").alias("row_count"),
                  F.count("item_weight").alias("known_weights"),
                  F.avg("item_weight").alias("avg_weight")).withColumn("_revision", F.lit(revision))

for name, data, expected in [("bronze_sales", bronze, len(raw)),
                              ("silver_sales", silver, len(raw)), ("gold_profile", gold, 1)]:
    table = f"{schema}.{name}"
    data.write.format("delta").mode("overwrite").saveAsTable(table)
    if spark.table(table).count() != expected:
        raise RuntimeError(f"Count mismatch in {table}")
    print(table, expected, revision)
