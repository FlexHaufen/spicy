import argparse
import importlib.metadata
import sys

import spicy.app as app
import spicy.config as cfg


def main() -> None:
    metadata = importlib.metadata.metadata(cfg.PROJECT_NAME)
    parser = argparse.ArgumentParser(prog=metadata["Name"], description=metadata["Summary"])
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {metadata['Version']}")
    parser.parse_args()

    sys.exit(app.Spicy().run())
