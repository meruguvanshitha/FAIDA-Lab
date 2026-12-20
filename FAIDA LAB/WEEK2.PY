from pathlib import Path
import time
import numpy as np
import pandas as pd

CSV_PATH = Path("retail_sales.csv")


def load_dataset(path: Path) -> pd.DataFrame:
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame({
        "order_id": [101, 102, 102, 103, 104, 105, 106, 107],
        "region": ["South", "West", "West", "North", "South", "East", "North", "West"],
        "units": ["5", "3", "3", None, "8", "2", "6", "four"],
        "unit_price": [250.0, 400.0, 400.0, 150.0, None, 600.0, 120.0, 300.0],
        "discount": [0.10, 0.05, 0.05, 0.0, 0.15, None, 0.05, 0.10],
    })


def main() -> None:
    df = load_dataset(CSV_PATH)

    print("--- Info & Head ---")
    print(df.info())
    print(df.head())

    # 1. Deduplicate & fix dtypes
    df = df.drop_duplicates().copy()
    df["units"] = pd.to_numeric(df["units"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["discount"] = pd.to_numeric(df["discount"], errors="coerce").fillna(0.0)

    # 2. Handle missing values
    df["units"] = df["units"].fillna(df["units"].median())
    df["unit_price"] = df["unit_price"].fillna(df["unit_price"].mean())

    # 3. Filter, derive column, sort, group & aggregate
    df["net_revenue"] = df["units"] * df["unit_price"] * (1.0 - df["discount"])
    filtered = df[df["net_revenue"] >= 500].sort_values(by="net_revenue", ascending=False)
    summary = df.groupby("region", as_index=False).agg(
        orders=("order_id", "count"),
        total_units=("units", "sum"),
        total_revenue=("net_revenue", "sum"),
        avg_revenue=("net_revenue", "mean"),
    )

    print("\n--- Filtered & Sorted ---")
    print(filtered[["order_id", "region", "net_revenue"]])
    print("\n--- Grouped Summary ---")
    print(summary)

    # 4. NumPy vectorized vs Python loop timing & equivalence
    n = 1_000_000
    rng = np.random.default_rng(42)
    units_arr = rng.integers(1, 20, size=n).astype(float)
    price_arr = rng.uniform(50.0, 500.0, size=n)
    disc_arr = rng.uniform(0.0, 0.3, size=n)

    t0 = time.perf_counter()
    loop_res = [
        units_arr[i] * price_arr[i] * (1.0 - disc_arr[i])
        for i in range(n)
    ]
    loop_time = time.perf_counter() - t0

    t0 = time.perf_counter()
    vec_res = units_arr * price_arr * (1.0 - disc_arr)
    vec_time = time.perf_counter() - t0

    max_diff = float(np.max(np.abs(vec_res - np.asarray(loop_res))))
    print(f"\nLoop time: {loop_time:.4f}s | Vectorized time: {vec_time:.4f}s | Max diff: {max_diff:.2e}")


if __name__ == "__main__":
    main()
