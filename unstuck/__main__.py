"""Command-line entry point for the research pipeline."""

import argparse

from .sources import ROOT, fetch, verify_raw


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    download = commands.add_parser("fetch", help="Download or verify cached public sources")
    download.add_argument(
        "--refresh", action="store_true", help="Replace sources with a new vintage"
    )
    commands.add_parser("build", help="Normalize the archived data without network access")
    commands.add_parser("verify", help="Verify complete source files against provenance hashes")
    args = parser.parse_args()
    if args.command == "fetch":
        fetch(refresh=args.refresh)
    elif args.command == "build":
        from .data import build

        manifest = build()
        for item in manifest["files"]:
            print(
                f"{item['path']}: {item['rows']} rows, "
                f"{item['first_period']} to {item['last_period']}"
            )
    else:
        print(f"Verified {len(verify_raw())} source files")
        if (ROOT / "data" / "processed" / "manifest.json").exists():
            from .data import verify_processed

            print(f"Verified {len(verify_processed()['files'])} processed tables")


if __name__ == "__main__":
    main()
