import logging.config

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,

    "formatters": {
        "standard": {
            "format": "%(asctime)s %(levelname)s [%(name)s] %(message)s",
        },
    },

    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "standard",
            "stream": "ext://sys.stdout",
        },
    },

    "root": {
        "level": "INFO",
        "handlers": ["console"],
    },

    "loggers": {
        "app": {"LEVEL": "INFO"},
        "celery": {"LEVEL": "WARNING"},
        "celery.worker": {"LEVEL": "WARNING"},
        "celery.task": {"LEVEL": "WARNING"},
    },
}


def configure_logging(level: str = "INFO") -> None:
    LOGGING["root"]["level"] = level
    logging.config.dictConfig(LOGGING)
