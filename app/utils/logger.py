import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parents[2]
LOG_DIR = BASE_DIR / "app" / "data" / "logs"


def setup_logger(
    name: str,
    level: int = logging.INFO
) -> logging.Logger:

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(level)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        "%Y-%m-%d %H:%M:%S"
    )

    # 🔹 Console
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # 🔹 Rotação automática diária
    file_handler = TimedRotatingFileHandler(
        LOG_DIR / "pipeline.log",
        when="midnight",      # gira à meia-noite
        interval=1,           # todo dia
        backupCount=30,       # mantém 30 dias
        encoding="utf-8"
    )

    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger