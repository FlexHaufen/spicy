import argparse
import sys
import importlib.metadata


PROJECT = "spicy"


def main() -> None:

    parser = argparse.ArgumentParser(
        prog=importlib.metadata.metadata(PROJECT)['Name'],
        description=importlib.metadata.metadata(PROJECT)['Summary']
    )

    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {importlib.metadata.version(PROJECT)}")
    args = parser.parse_args()


    print("Hello, spicy!")
    #sys.exit(app.Pinpoint(channel=args.channel).run())