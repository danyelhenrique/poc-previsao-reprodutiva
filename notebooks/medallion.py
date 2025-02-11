# Databricks notebook source
# Bronze (bruto) -> Silver (limpo) -> Gold (pronto para o modelo), com dados sintéticos
from pyspark.sql import functions as F

spark.sql("CREATE SCHEMA IF NOT EXISTS main.bronze")
spark.sql("CREATE SCHEMA IF NOT EXISTS main.silver")
spark.sql("CREATE SCHEMA IF NOT EXISTS main.gold")

bronze = (spark.range(5000)
    .withColumn("id", F.concat(F.lit("M"), (F.col("id") % 800).cast("string")))
    .withColumn("paridade", (F.rand(1) * 8 + 1).cast("int"))
    .withColumn("dias_desmame_cio", (F.rand(2) * 12 + 3).cast("int"))
    .withColumn("escore_corporal", F.round(F.randn(3) * 0.5 + 3, 1))
    .withColumn("temperatura_c", F.round(F.randn(4) * 4 + 26, 1))
    .withColumn("registrado_em", F.current_timestamp()))
bronze.write.mode("overwrite").saveAsTable("main.bronze.eventos")

silver = (spark.table("main.bronze.eventos")
    .filter(F.col("escore_corporal").between(1, 5))
    .filter(F.col("temperatura_c").between(-5, 50)))
silver.write.mode("overwrite").saveAsTable("main.silver.eventos")

# Golden table: o registro mais recente de cada matriz
from pyspark.sql.window import Window
w = Window.partitionBy("id").orderBy(F.col("registrado_em").desc(), F.col("dias_desmame_cio"))
gold = spark.table("main.silver.eventos").withColumn("n", F.row_number().over(w)).filter("n = 1").drop("n")
gold.write.mode("overwrite").saveAsTable("main.gold.matrizes")
