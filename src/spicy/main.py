import argparse
import sys
import importlib.metadata

import spicy.app as app
import spicy.config as cfg


def main() -> None:

    parser = argparse.ArgumentParser(
        prog=importlib.metadata.metadata(cfg.PROJECT_NAME)['Name'],
        description=importlib.metadata.metadata(cfg.PROJECT_NAME)['Summary']
    )

    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {importlib.metadata.version(cfg.PROJECT_NAME)}")
    args = parser.parse_args()

    sys.exit(app.Spicy().run())