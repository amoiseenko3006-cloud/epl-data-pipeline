import logging

def setup_logging():
    logging.basicConfig(
        level = logging.INFO,
        format = "%(asctime)s %(levelname)s %(filename)s:%(lineno)d %(message)s",
        handlers= [
            logging.StreamHandler(),
            logging.FileHandler("logs/etl.log", encoding="utf-8")
        ]
    )