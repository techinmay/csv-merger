[README.md](https://github.com/user-attachments/files/30383635/README.md)
# CSV Merger

A Python command-line tool for combining multiple CSV files into one.
Supports two merge modes:

- **Stack** — concatenate rows from several files on top of each other
  (e.g. combining monthly exports, multiple contact lists, or sales
  reports that share the same columns).
- **Join** — merge files side by side on a shared key column, like a
  SQL `JOIN` or Excel `VLOOKUP` (e.g. combining a customers file with an
  orders file on `customer_id`).

## Installation

```bash
git clone https://github.com/<your-username>/csv-merger.git
cd csv-merger
pip install -r requirements.txt
```

## Usage

### Stack mode (default) — combine rows from multiple files

```bash
python3 csv_merger.py file1.csv file2.csv file3.csv -o merged.csv
```

Add `--dedupe` to drop exact duplicate rows after combining:

```bash
python3 csv_merger.py jan.csv feb.csv -o merged.csv --dedupe
```

### Join mode — merge files on a shared column

```bash
python3 csv_merger.py customers.csv orders.csv -o merged.csv \
    --mode join --key customer_id --how left
```

`--how` accepts `inner` (default), `left`, `right`, or `outer` — same
semantics as a SQL join.

### Options

| Flag | Default | Description |
|---|---|---|
| `-o`, `--output` | `merged.csv` | Where to write the merged CSV |
| `--mode` | `stack` | `stack` to concatenate rows, `join` to merge on a key column |
| `--key` | — | Column name to join on (required for `--mode join`) |
| `--how` | `inner` | Join type: `inner`, `left`, `right`, `outer` |
| `--dedupe` | off | In stack mode, remove exact duplicate rows after merging |
| `--report` | `merge_report.txt` | Where to write a plain-text summary |

Sample files (`sample_jan.csv`, `sample_feb.csv`, `sample_customers.csv`,
`sample_orders.csv`) are included so you can try both modes right away.

## Running the tests

```bash
python3 -m pytest test_csv_merger.py -v
```

## Other ways to merge CSVs

Beyond this script, here are quick recipes for merging CSVs using tools you
may already have installed.

### Plain Python (no dependencies, stack mode)

If you don't want to install pandas, you can stack same-column CSVs with
just the standard library:

```python
import csv
import glob

files = glob.glob("*.csv")   # merges every CSV in the current folder
with open("merged.csv", "w", newline="", encoding="utf-8") as out_f:
    writer = None
    for i, path in enumerate(files):
        with open(path, newline="", encoding="utf-8") as in_f:
            reader = csv.reader(in_f)
            header = next(reader)
            if writer is None:
                writer = csv.writer(out_f)
                writer.writerow(header)
            writer.writerows(reader)
```

For a **join** (merge on a key column) without pandas, use the standard
`csv.DictReader`, build a dictionary keyed by the join column from the
second file, then look up matches while writing rows from the first file
— this is essentially what `join_merge()` in `csv_merger.py` does with
pandas under the hood, so for anything beyond a simple 2-file join it's
easier to just use this repo's script.

### Notepad++

Notepad++ doesn't merge files natively (the old "Combine" plugin is no
longer maintained), so the practical route is:

1. Put all the CSVs you want to merge in one folder.
2. Open a terminal (Command Prompt) in that folder.
3. Run: `copy *.csv merged.csv` (Windows) — this concatenates the files
   byte-for-byte, so it only works cleanly if just the **first** file
   should keep its header row and the rest don't repeat one.
4. Open `merged.csv` in Notepad++ to spot-check and clean up manually
   (e.g. delete any duplicated header rows using Find & Replace with
   regex mode).

This is fine for a quick one-off, but it doesn't dedupe rows or align
mismatched columns — use this repo's script or Power Query for that.

### Power Query (Excel / Power BI)

Power Query can combine a whole folder of CSVs with the same structure
directly in Excel:

1. **Data** tab → **Get Data** → **From File** → **From Folder**, and
   point it at the folder containing your CSVs.
2. In the preview window, click **Combine** → **Combine & Transform Data**.
   Power Query auto-detects the file type from the first CSV found.
3. Review the combined preview, adjust column types/headers if needed in
   the Query Editor, then click **Close & Load** to bring the merged data
   into a worksheet.

This is a good option if you're already working in Excel and want a
repeatable, refreshable merge (re-running the query picks up new files
automatically).

### PowerShell

For a same-structure "stack" merge:

```powershell
Get-ChildItem -Path "C:\path\to\csvs" -Filter *.csv |
    Select-Object -ExpandProperty FullName |
    Import-Csv |
    Export-Csv "C:\path\to\csvs\merged.csv" -NoTypeInformation
```

Or, for just two files:

```powershell
$csv1 = Import-Csv -Path "file1.csv"
$csv2 = Import-Csv -Path "file2.csv"
$csv1 + $csv2 | Export-Csv -Path "merged.csv" -NoTypeInformation
```

To also drop exact duplicate rows, pipe through `Sort-Object -Unique`
before `Export-Csv`. PowerShell's `Import-Csv`/`Export-Csv` handle quoting
and headers correctly, so it's a solid built-in option on Windows when you
don't want to install Python or pandas.

## Alternative: SysTools CSV Merger (commercial GUI tool)

If you'd rather use a point-and-click desktop application instead of this
script, **SysTools CSV Merger** is a paid Windows/Mac utility built for
the same "combine many CSVs into one" job.

**What it offers:**
- A standalone GUI app for combining multiple CSV files while keeping the original formatting, column order, and structure intact.
- Batch processing — you can add individual files or a whole folder, and merge large numbers of CSVs in one run.
- Options for handling column and header differences: it aligns columns automatically across files and lets you choose whether to keep headers from every file or just the first one.
- A choice of whether or not to remove duplicate rows during the merge, plus a downloadable report once the merge finishes.
- Support for large files (into the gigabytes) without needing Excel installed.
- Windows/Mac only and commercial — a free demo is typically limited (e.g. capped record counts); check the vendor site for current pricing and limits.

**Basic steps to use it:**
1. Download and install SysTools CSV Merger from the vendor's site.
2. Launch it and use "Add File(s)" or "Add Folder" to load the CSVs you want to combine.
3. Preview the list of files, and set a primary/reference file if prompted.
4. Choose your header and duplicate-handling preferences.
5. Pick a destination path and click "Merge" to run the process, then check the generated report.

> This is a third-party commercial product, not affiliated with this
> repository. See the vendor's official page for current features, system
> requirements, and pricing: https://www.systoolsgroup.com/csv/merger/

**When to use which:**
- Use **this script** if you're comfortable with the command line, want a
  free/open-source and scriptable solution, need a **join** (not just
  stacking) on a key column, or want to automate merging as part of a
  pipeline.
- Use **SysTools** if you prefer a GUI, need to merge very large files or
  entire folders without writing code, or want built-in reporting without
  scripting.

## License

MIT — see [LICENSE](LICENSE).
