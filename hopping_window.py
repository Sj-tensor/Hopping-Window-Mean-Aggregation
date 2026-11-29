"""Hopping window mean aggregation (CMPE 256).

Same logic as the course file original/Hoppingwindow_100periods.py, with 3 changes so the run
can be checked and repeated:
  1. A fixed random seed (42), so the output is always the same.
  2. The full table is printed and saved (pandas normally hides rows 6-95).
  3. The chart is saved to a PNG, and a second method builds each hopping window by hand
     to prove the pandas one-liner gives the right means.
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SEED = 42
WINDOW = pd.Timedelta("3h")  # window duration
HOP = pd.Timedelta("1h")     # hop interval (a new window starts every hour)


def make_readings(seed=SEED):
    """100 hourly sensor readings, values 1-9 (same as the course file)."""
    np.random.seed(seed)
    data = {
        "timestamp": pd.date_range(start="2024-01-01", periods=100, freq="h"),
        "value": np.random.randint(1, 10, 100),
    }
    return pd.DataFrame(data).set_index("timestamp")


def hopping_mean_pandas(df):
    """The course method: 3h rolling mean, shifted up 1 row.

    rolling("3h") at time t covers (t-3h, t] = {t-2h, t-1h, t}.
    shift(-1) moves that result up one row, so row t gets the window {t-1h, t, t+1h}.
    """
    return df["value"].rolling(window="3h", min_periods=1).mean().shift(-1)


def hopping_windows(df, window=WINDOW, hop=HOP):
    """Build every hopping window by hand: start, end, readings, mean."""
    rows = []
    start = df.index[0] - hop  # first window that holds the first reading at its end
    while start <= df.index[-1]:
        end = start + window
        values = df.loc[(df.index >= start) & (df.index < end), "value"]
        rows.append({"window_start": start, "window_end": end, "count": len(values),
                     "mean": values.mean()})
        start += hop
    return pd.DataFrame(rows)


def main():
    pd.set_option("display.max_rows", None)
    df = make_readings()
    df["hopping_mean"] = hopping_mean_pandas(df)

    # Check: row t must equal the hand-built window that starts at t-1h.
    windows = hopping_windows(df).set_index("window_start")
    by_hand = windows["mean"].reindex(df.index - HOP).to_numpy()
    full = df.index[:-1]  # the last row has no next reading, so pandas gives NaN
    ok = np.allclose(df.loc[full, "hopping_mean"], by_hand[:-1])

    print(f"Hopping window: size=3h, hop=1h, readings={len(df)}, seed={SEED}\n")
    print(df)
    print("\nFull 3-reading windows (first 10):")
    print(windows[windows["count"] == 3].head(10))
    print(f"\nSummary: {windows['count'].eq(3).sum()} full windows of 3 readings, "
          f"{len(windows)} windows in total")
    print(f"Mean of raw values:     {df['value'].mean():.4f}   std {df['value'].std():.4f}")
    print(f"Mean of hopping means:  {df['hopping_mean'].mean():.4f}   "
          f"std {df['hopping_mean'].std():.4f}")
    print(f"Pandas method matches hand-built windows: {ok}")

    df.reset_index().to_csv("output/hopping_mean.csv", index=False)
    windows.reset_index().to_csv("output/hopping_windows.csv", index=False)

    out = df.reset_index()
    plt.figure(figsize=(12, 5))
    plt.plot(out["timestamp"], out["value"], label="Original Data", alpha=0.5, marker=".")
    plt.plot(out["timestamp"], out["hopping_mean"], label="Hopping Mean (3h window, 1h hop)",
             linewidth=2)
    plt.title("Sensor readings vs hopping window mean")
    plt.xlabel("timestamp")
    plt.ylabel("value")
    plt.legend()
    plt.tight_layout()
    plt.savefig("output/hopping_mean.png", dpi=120)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
