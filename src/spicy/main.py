import argparse
import sys
import importlib.metadata

import spicy.app as app


PROJECT = "spicy"


def main() -> None:

    parser = argparse.ArgumentParser(
        prog=importlib.metadata.metadata(PROJECT)['Name'],
        description=importlib.metadata.metadata(PROJECT)['Summary']
    )

    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {importlib.metadata.version(PROJECT)}")
    args = parser.parse_args()


    sys.exit(app.Pinpoint().run())