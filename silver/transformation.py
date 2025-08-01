import os
import logging
from pyspark.sql import SparkSession
from pyspark.sql.functions import col

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def transform_earthquake_data(input_path, output_path):
    logging.info("Starting earthquake data transformation.")

    # Initialize Spark session
    try:
        spark = SparkSession.builder.appName("EarthquakeDataTransform").getOrCreate()
        logging.info("Spark session initialized.")
    except Exception as e:
        logging.error(f"Failed to initialize Spark session: {e}")
        return

    # Extract paths and file structure
    try:
        filename_with_ext = os.path.basename(input_path)          # e.g., daily.json
        filename = os.path.splitext(filename_with_ext)[0]         # e.g., daily
        date_folder = os.path.basename(os.path.dirname(input_path))  # e.g., 20250506

        output_dir = os.path.join(output_path, date_folder)       # e.g., ./silver/20250506
        output_file = f"{filename}.csv"                           # e.g., daily.csv
        full_output_path = os.path.join(output_dir, output_file)  # final path

        os.makedirs(output_dir, exist_ok=True)
        logging.info(f"Output directory ensured: {output_dir}")
    except Exception as e:
        logging.error(f"Failed to prepare file paths: {e}")
        return

    # Read JSON
    try:
        df = spark.read.option("multiline", "true").json(input_path)
        logging.info(f"Input JSON read successfully from: {input_path}")
    except Exception as e:
        logging.error(f"Failed to read JSON file: {e}")
        return

    # Transform
    try:
        if 'features' in df.columns:
            features_df = df.selectExpr("explode(features) as feature") \
                .select(
                    "feature.id",
                    "feature.properties.mag",
                    "feature.properties.place",
                    "feature.properties.time",
                    col("feature.geometry.coordinates").getItem(0).alias("longitude"),
                    col("feature.geometry.coordinates").getItem(1).alias("latitude"),
                    col("feature.geometry.coordinates").getItem(2).alias("depth")
                ) \
                .withColumnRenamed("id", "earthquake_id") \
                .withColumnRenamed("mag", "magnitude") \
                .withColumnRenamed("place", "location") \
                .withColumnRenamed("time", "timestamp")

            flattened_df = features_df
            logging.info("JSON data flattened and transformed from 'features' array.")
        else:
            logging.error("The JSON file does not contain a 'features' field at the top level.")
            return
    except Exception as e:
        logging.error(f"Failed to transform data: {e}")
        return

    # Write CSV
    try:
        flattened_df.write.csv(full_output_path, header=True, mode="overwrite")
        logging.info(f"CSV successfully written to: {full_output_path}")
    except Exception as e:
        logging.error(f"Failed to write CSV file: {e}")
        return

    logging.info("Earthquake data transformation completed successfully.")
