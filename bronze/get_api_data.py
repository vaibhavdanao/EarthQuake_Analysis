import os
import sys
import requests
from datetime import datetime
from loguru import logger
import os

# Add parent directory to the system path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config import main

logger.remove()
logger.add(sys.stderr, level="INFO")

class FeatchData:

    def __init__(self, path="", url_daily="", url_monthly=""):
        self.path = path
        self.url_daily = url_daily
        self.url_monthly = url_monthly

    def fetch_api_data(self):
        urls = {
            "daily": self.url_daily,
            "monthly": self.url_monthly
        }
        try:
            input_path = []
            for key, url in urls.items():
                # logger.info(f"Fetching {key} data from URL: {url}")
                if not url:
                    logger.warning(f"No URL provided for {key}, skipping...")
                    continue

                response = requests.get(url)
                # logger.info(f"Response status for {key}: {response.status_code}")
                
                if response.status_code != 200:
                    logger.error(f"Error loading API for {key}: {response.text}")
                else:
                    label = datetime.now().strftime("%Y%m%d")
                    path = f"{self.path}/{label}"
                    os.makedirs(path, exist_ok=True)
                    with open(f"{path}/{key}.json", "wb") as file:
                        file.write(response.content)
                    logger.info(f"Data for {key} downloaded successfully")  
                    input_path.append(f"{path}/{key}.json")
            return input_path
        except Exception as e:
            logger.exception("Something went wrong during fetch")

