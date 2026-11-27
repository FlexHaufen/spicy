import logging


class ColorFormatter(logging.Formatter):
    RESET = "\033[0m"
    BOLD = "\033[1m"
    COLORS = {
        logging.DEBUG:      "\033[35m",     # purple
        logging.INFO:       "\033[36m",     # cyan
        logging.WARNING:    "\033[33m",     # yellow
        logging.ERROR:      "\033[31m",     # red
        logging.CRITICAL:   "\033[37;41m",  # white on red background
    }

    def format(self, record):
        color = self.COLORS.get(record.levelno, "")
        levelname = record.levelname
        # pad before coloring so the escape codes don't break the alignment
        record.levelname = f"{self.BOLD}{color}{levelname:<8}{self.RESET}"
        try:
            return super().format(record)
        finally:
            record.levelname = levelname


__handler = logging.StreamHandler()
__handler.setFormatter(ColorFormatter(
    fmt="[%(asctime)s] [%(levelname)s] %(filename)s: %(message)s",
    datefmt=" %Y-%m-%d %H:%M:%S",
))

logging.basicConfig(
    level=logging.INFO,
    handlers=[__handler],
)

log = logging.getLogger(__name__)