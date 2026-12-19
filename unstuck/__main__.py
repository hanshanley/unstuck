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
    commands.add_parser(
        "analyze", help="Create comparisons, inference and the takeaway-led synthesis"
    )
    commands.add_parser("charts", help="Render publication charts and exact plotted data")
    commands.add_parser("bundle", help="Package complete data, charts, and reproduction code")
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
    elif args.command == "analyze":
        from .analysis import analyze

        analyze()
        print("Wrote reports/overview.md, technical baseline, sector report and claim ledger")
    elif args.command == "charts":
        from .charts import charts

        print(
            f"Wrote {len(charts()['files'])} chart artifacts, including plotted data and previews"
        )
    elif args.command == "bundle":
        from .release import bundle

        manifest = bundle()
        print(
            f"Wrote downloads/{manifest['file']}: {len(manifest['files'])} complete artifact files"
        )
    else:
        print(f"Verified {len(verify_raw())} source files")
        if (ROOT / "data" / "processed" / "manifest.json").exists():
            from .data import verify_processed

            print(f"Verified {len(verify_processed()['files'])} processed tables")
        if (ROOT / "reports" / "manifest.json").exists():
            from .analysis import verify_analysis

            print(f"Verified {len(verify_analysis()['files'])} analysis outputs")
        if (ROOT / "publication" / "manifest.json").exists():
            from .charts import verify_charts

            print(f"Verified {len(verify_charts()['files'])} chart artifacts")
        if (ROOT / "downloads" / "manifest.json").exists():
            from .release import verify_bundle

            result = verify_bundle()
            where = "archive and manifest" if result["archive_verified"] else "manifest only"
            print(f"Verified {len(result['files'])} download members ({where})")


if __name__ == "__main__":
    main()
