import logging

logging.basicConfig(
    filename="python/reports/application.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)

logging.info("Infrastructure application started")
logging.warning("RAM usage is high")
logging.error("Example error event")

print("Logging demonstration completed.")