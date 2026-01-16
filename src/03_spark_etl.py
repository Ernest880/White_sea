# src/03_spark_etl.py
import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date, avg, sum, count, when, log10


def main():
    spark = SparkSession.builder \
        .appName("SAR ETL with Spark") \
        .master("local[*]") \
        .getOrCreate()

    try:
        # Указываем ТОЛЬКО Parquet-файлы
        parquet_dir_local = r"C:\Users\1\PycharmProjects\sar-white-sea\data\parquet"
        parquet_files = [
            f"file:///{os.path.join(parquet_dir_local, f).replace(os.sep, '/')}"
            for f in os.listdir(parquet_dir_local)
            if f.endswith('.parquet')
        ]

        if not parquet_files:
            raise FileNotFoundError("Не найдено Parquet-файлов в папке data/parquet")

        df = spark.read.parquet(*parquet_files)
        print(f"✅ Загружено {df.count():,} записей")

        # Преобразуем vv_linear → vv_db
        df = df.withColumn(
            "vv_db_safe",
            when(col("vv_linear") > 0, col("vv_linear")).otherwise(1e-10)
        ).withColumn(
            "vv_db",
            10 * log10(col("vv_db_safe"))
        )

        # Классификация льда
        df = df.withColumn("is_ice", when(col("vv_db") < -18, 1).otherwise(0))

        # Агрегация по дням
        daily_agg = df.groupBy(to_date("timestamp").alias("date")) \
            .agg(
            avg("vv_db").alias("avg_vv_db"),
            sum("is_ice").alias("ice_pixels_count"),
            count("*").alias("total_pixels_count")
        )
        daily_agg = daily_agg.withColumn(
            "ice_percentage",
            (col("ice_pixels_count") / col("total_pixels_count") * 100)
        ).orderBy("date")

        # Сохраняем результат
        output_path = r"C:\Users\1\PycharmProjects\sar-white-sea\output\sar_daily_agg"
        os.makedirs(output_path, exist_ok=True)

        daily_agg.toPandas().to_parquet(os.path.join(output_path, "result_spark.parquet"), index=False)
        daily_agg.toPandas().to_csv(os.path.join(output_path, "result_spark.csv"), index=False)

        print("✅ Результат сохранён!")
        daily_agg.show()

    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()

    finally:
        spark.stop()


if __name__ == "__main__":
    main()