import logging
import logging.config
from logging.handlers import TimedRotatingFileHandler
import os

# Carpeta de logs
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)  # crea la carpeta si no existe

LOG_FILE = os.path.join(LOG_DIR, "etl_extraction.log")

def setup_logging():
    logging_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            }
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "default",
                "level": "DEBUG",
            },
            "file": {
                "class": "logging.handlers.TimedRotatingFileHandler",
                "filename": LOG_FILE,
                "formatter": "default",
                "level": "DEBUG",
                "encoding": "utf-8",
                # --- Configuración de rotación ---
                "when": "midnight",   # rota cada medianoche
                "backupCount": 30,    # mantener 30 días
                "utc": False          # usa hora local
            },
        },
        "root": {
            "level": "INFO",
            "handlers": ["console", "file"]
        },
    }
    logging.config.dictConfig(logging_config)

    # Personalizar el sufijo para que sea process-YYYY-MM-DD.log
    for handler in logging.getLogger().handlers:
        if isinstance(handler, TimedRotatingFileHandler):
            handler.suffix = "%Y-%m-%d"          # sufijo de fecha
            handler.extMatch = r"^\d{4}-\d{2}-\d{2}$"  # regex para reconocer los archivos rotados