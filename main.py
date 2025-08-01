from loguru import logger
import schedule
import time
from bronze.get_api_data import *
from silver.transformation import *
from config.main import *

# Define the job that runs every 2 minutes
def job():
    try:
        logger.info("🏁 Starting scheduled earthquake data job...")

        # Initialize API data fetcher with daily and monthly URLs
        obj = FeatchData(
            url_daily=main.url_daily,
            url_monthly=main.url_monthly,
            path=main.path
        )

        # Fetch the JSON files and return the list of their paths
        path_list = obj.fetch_api_data()
        logger.info(f"📥 Input paths fetched: {path_list}")

        # Loop through each file path and apply the transformation
        for input_path in path_list:
            logger.info(f"🔄 Processing file: {input_path}")
            logger.info(f"📤 Output path: {main.output_path}")
            transform_earthquake_data(input_path, main.output_path)

        logger.info("✅ Job completed successfully.\n")
    except Exception as e:
        logger.error(f"❌ Scheduled job failed: {e}")

# Schedule the job to run every 2 minutes
schedule.every(2).minutes.do(job)

# Entry point for the script
if __name__ == "__main__":
    logger.info("⏱️ Scheduler started. Running job every 2 minutes.")
    job()  # Optional: Run once immediately

    # Infinite loop to keep the scheduler running
    while True:
        schedule.run_pending()
        time.sleep(1)
