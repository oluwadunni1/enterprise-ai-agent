"""Logging setup — call once at application startup.

Loads config/logging.yaml and ensures the logs/ directory exists.
Every module then uses:

    import logging
    logger = logging.getLogger("core.module_name")
"""

from __future__ import annotations

import logging
import logging.config
from pathlib import Path

import yaml


_ROOT = Path(__file__).resolve().parent.parent  # project root
_LOG_DIR = _ROOT / "logs"
_LOG_CONFIG = Path(__file__).resolve().parent / "logging.yaml"


def setup_logging() -> None:
    """Load structured logging configuration from YAML.

    Creates the logs/ directory if it doesn't exist.
    Falls back to basicConfig if the YAML file is missing.
    """
    _LOG_DIR.mkdir(exist_ok=True)

    if _LOG_CONFIG.exists():
        with open(_LOG_CONFIG) as f:
            config = yaml.safe_load(f)

        # Resolve relative log file path to absolute
        file_handler = config.get("handlers", {}).get("file", {})
        if "filename" in file_handler:
            file_handler["filename"] = str(_LOG_DIR / Path(file_handler["filename"]).name)

        logging.config.dictConfig(config)
    else:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        )

    logging.getLogger(__name__).info(
        "Logging initialized (config=%s, log_dir=%s)",
        _LOG_CONFIG if _LOG_CONFIG.exists() else "basicConfig",
        _LOG_DIR,
    )
