

from spicy.log import log


class Pinpoint:

    def __init__(self) -> None:
        log.info("Initializing spicy...")


    def run(self) -> int:
        """Runs the test loop until the user quits. Returns the exit code."""
        log.info("Terminating spicy...")
        return 0