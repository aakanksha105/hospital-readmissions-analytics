"""From the hospital-readmissions-analytics root, run python readmissions_etl.py
with PySpark 4 and Java 17 or 21. Optional arguments: input CSV and new output directory.
"""
import sys
from pyspark.sql import SparkSession, functions as F

def run(spark, source="data/cms-input.csv", output="results/spark"):
    raw = spark.read.option("header", True).option("mode", "FAILFAST").csv(source)
    clean = raw.select(
        "facility_id", "facility_name", "state", "measure_id",
        F.to_date("start_date", "MM/dd/yyyy").alias("period_start"),
        F.to_date("end_date", "MM/dd/yyyy").alias("period_end"),
        F.expr("try_cast(score as double)").alias("score"),
        F.expr("try_cast(denominator as long)").alias("cases"),
        F.nullif("compared_to_national", F.lit("Not Available")).alias("cms_comparison")
    ).cache()
    keys = ["facility_id", "measure_id", "period_start", "period_end"]
    if clean.dropna(subset=keys).select(*keys).distinct().count() != clean.count():
        raise ValueError("Missing or duplicate facility, measure or reporting period")
    summary = clean.groupBy("state", "measure_id", "period_start", "period_end").agg(
        F.count("*").alias("hospitals_listed"),
        F.count("score").alias("hospitals_scored"),
        F.round(F.avg("score"), 2).alias("mean_hospital_score"),
        F.round(100 * F.count("score") / F.count("*"), 1).alias("coverage_pct"))
    clean.write.parquet(output + "/clean")
    summary.write.parquet(output + "/state_summary")
    print("Processed", clean.count(), "rows")
    clean.unpersist()

if __name__ == "__main__":
    spark = SparkSession.builder.appName("CMS Readmissions").getOrCreate()
    try:
        run(spark, *sys.argv[1:])
    finally:
        spark.stop()
