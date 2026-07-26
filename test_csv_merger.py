import pandas as pd
from csv_merger import stack_merge, join_merge


def write_csv(path, rows, header):
    with open(path, "w", encoding="utf-8") as f:
        f.write(",".join(header) + "\n")
        for row in rows:
            f.write(",".join(row) + "\n")


def test_stack_merge_combines_rows(tmp_path):
    f1 = tmp_path / "a.csv"
    f2 = tmp_path / "b.csv"
    write_csv(f1, [["Alice", "a@example.com"]], ["name", "email"])
    write_csv(f2, [["Bob", "b@example.com"]], ["name", "email"])

    merged, removed = stack_merge([str(f1), str(f2)])
    assert len(merged) == 2
    assert removed == 0
    assert set(merged["name"]) == {"Alice", "Bob"}


def test_stack_merge_dedupes_exact_rows(tmp_path):
    f1 = tmp_path / "a.csv"
    f2 = tmp_path / "b.csv"
    write_csv(f1, [["Bob", "b@example.com"]], ["name", "email"])
    write_csv(f2, [["Bob", "b@example.com"], ["Carol", "c@example.com"]], ["name", "email"])

    merged, removed = stack_merge([str(f1), str(f2)], dedupe=True)
    assert len(merged) == 2
    assert removed == 1


def test_join_merge_left_join(tmp_path):
    f1 = tmp_path / "customers.csv"
    f2 = tmp_path / "orders.csv"
    write_csv(f1, [["1", "Alice"], ["2", "Bob"]], ["customer_id", "name"])
    write_csv(f2, [["1", "100"]], ["customer_id", "order_total"])

    merged = join_merge([str(f1), str(f2)], key="customer_id", how="left")
    assert len(merged) == 2
    bob_row = merged[merged["name"] == "Bob"]
    assert bob_row["order_total"].iloc[0] == "" or pd.isna(bob_row["order_total"].iloc[0])


def test_join_merge_inner_join_drops_unmatched(tmp_path):
    f1 = tmp_path / "customers.csv"
    f2 = tmp_path / "orders.csv"
    write_csv(f1, [["1", "Alice"], ["2", "Bob"]], ["customer_id", "name"])
    write_csv(f2, [["1", "100"]], ["customer_id", "order_total"])

    merged = join_merge([str(f1), str(f2)], key="customer_id", how="inner")
    assert len(merged) == 1
    assert merged["name"].iloc[0] == "Alice"
