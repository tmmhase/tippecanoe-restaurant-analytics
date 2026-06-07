"""Allow running ETL pipeline via python -m etl.pipeline."""

from etl.pipeline import run_pipeline

if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Run Tippecanoe ETL pipeline")
    parser.add_argument("--sample", action="store_true")
    parser.add_argument("--skip-scrape", action="store_true")
    parser.add_argument("--skip-load", action="store_true")
    args = parser.parse_args()

    result = run_pipeline(
        use_sample=args.sample,
        skip_scrape=args.skip_scrape,
        skip_load=args.skip_load,
    )
    print(json.dumps(result, indent=2, default=str))
