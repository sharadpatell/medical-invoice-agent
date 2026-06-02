import logging
import os
from datetime import datetime

log_dir = "data/orders"
os.makedirs(log_dir, exist_ok=True)

log_filename = f"{log_dir}/agent_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(log_filename),
        logging.StreamHandler()
    ]
)

def get_logger(name: str):
    return logging.getLogger(name)