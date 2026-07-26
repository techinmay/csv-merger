#!/usr/bin/env python3
"""
CSV Merger
----------
Combine two or more CSV files into one, in either of two modes:

  1. "stack"  - Concatenate rows from all files on top of each other
                (like appending). Columns are unioned; missing values
                become blank. Great for combining monthly exports,
                multiple contact lists, sales reports, etc.

  2. "join"   - Merge files side-by-side on a shared key column
                (like a VLOOKUP / SQL JOIN). Supports inner, left,
                right, and outer joins.

Usage:
    # Stack mode (default) - combine rows from multiple files
    python3 csv_merger.py file1.csv file2.csv file3.csv -o merged.csv

    # Stack mode + drop exact duplicate rows after combining
    python3 csv_merger.py file1.csv file2.csv -o merged.csv --dedupe

    # Join mode - merge two files on a shared column
    python3 csv_merger.py customers.csv orders.csv -o merged.csv \\
        --mode join --key customer_id --how left
"""

import argparse
import sys
from pathlib import Path

import pandas as pd


def stack_merge(paths, dedupe=False):
    frames = []
    for p in paths:
        df = pd.read_csv(p, dtype=str, keep_default_na=False)
        df["__source_file__"] = Path(p).name
        frames.append(df)

    merged = pd.concat(frames, ignore_index=True, sort=False)

    if dedupe:
        compare_cols = [c for c in merged.columns if c != "__source_file__"]
        before = len(merged)
        merged = merged.drop_duplicates(subset=compare_cols, keep="first")
        removed = before - len(merged)
    else:
        removed = 0

    return merged, removed


def join_merge(paths, key, how):
    if len(paths) < 2:
        raise ValueError("Join mode requires at least 2 CSV files.")

    merged = pd.read_csv(paths[0], dtype=str, keep_default_na=False)
    if key not in merged.columns:
        raise ValueError(f"Key column '{key}' not found in {paths[0]}. "
                          f"Available columns: {list(merged.columns)}")

    for p in paths[1:]:
        df = pd.read_csv(p, dtype=str, keep_default_na=False)
        if key not in df.columns:
            raise ValueError(f"Key column '{key}' not found in {p}. "
                              f"Available columns: {list(df.columns)}")
        merged = merged.merge(df, on=key, how=how, suffixes=("", f"_{Path(p).stem}"))

    return merged


def main():
    parser = argparse.ArgumentParser(
        description="Merge multiple CSV files by stacking rows or joining on a key column.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("files", nargs="+", help="Two or more CSV files to merge")
    parser.add_argument("-o", "--output", default="merged.csv", help="Output CSV file path")
    parser.add_argument("--mode", choices=["stack", "join"], default="stack",
                         help="'stack' concatenates rows (default); 'join' merges columns on a key")
    parser.add_argument("--key", help="Column name to join on (required for --mode join)")
    parser.add_argument("--how", choices=["inner", "left", "right", "outer"], default="inner",
                         help="Join type when --mode join is used (default: inner)")
    parser.add_argument("--dedupe", action="store_true",
                         help="In stack mode, drop exact duplicate rows after merging")
    parser.add_argument("--report", default="merge_report.txt", help="Path to write a text summary")
    args = parser.parse_args()

    if len(args.files) < 2:
        print("Please provide at least 2 CSV files to merge.", file=sys.stderr)
        sys.exit(1)

    for f in args.files:
        if not Path(f).exists():
            print(f"File not found: {f}", file=sys.stderr)
            sys.exit(1)

    report_lines = [f"Mode: {args.mode}", f"Input files: {', '.join(args.files)}", ""]

    if args.mode == "stack":
        merged, removed = stack_merge(args.files, dedupe=args.dedupe)
        report_lines.append(f"Total rows after stacking: {len(merged)}")
        if args.dedupe:
            report_lines.append(f"Duplicate rows removed: {removed}")
        report_lines.append(f"Columns: {[c for c in merged.columns if c != '__source_file__']}")
    else:
        if not args.key:
            print("--key is required when --mode join is used.", file=sys.stderr)
            sys.exit(1)
        merged = join_merge(args.files, args.key, args.how)
        report_lines.append(f"Join key: {args.key}")
        report_lines.append(f"Join type: {args.how}")
        report_lines.append(f"Total rows after join: {len(merged)}")
        report_lines.append(f"Columns: {list(merged.columns)}")

    merged.to_csv(args.output, index=False)

    with open(args.report, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))

    print("\n".join(report_lines))
    print(f"\nMerged CSV written to: {args.output}")
    print(f"Report written to: {args.report}")


if __name__ == "__main__":
    main()
