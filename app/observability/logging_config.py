import logging


def setup_logging():
    """
    Configure application logging.
    """

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )


def get_logger(name: str):
    """
    Return a logger for any application file.
    """

    return logging.getLogger(name)