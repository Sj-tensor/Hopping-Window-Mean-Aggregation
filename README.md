# Hopping Window Mean Aggregation

CMPE 256 (Recommender Systems). A sensor sends a temperature reading at a fixed rate. A stream processor wants smaller, smoother summaries, so it takes the **mean of each hopping window**. This repo runs the course script and shows its output.

![Original readings vs hopping window mean](output/hopping_mean.png)

## What a hopping window is

A hopping window has two settings:

- **Size** (here **3h**): how much time one window covers.
- **Hop** (here **1h**): how often a new window starts.

The hop is smaller than the size, so the windows **overlap**. Each reading is in up to 3 windows. If hop = size, you get a tumbling window (no overlap). If a window starts at every event, you get a sliding window.

```mermaid
gantt
    dateFormat HH:mm
    axisFormat %H:%M
    title Hopping windows (size 3h, hop 1h)
    section Readings
    r0 7 :milestone, 00:00, 0m
    r1 4 :milestone, 01:00, 0m
    r2 8 :milestone, 02:00, 0m
    r3 5 :milestone, 03:00, 0m
    r4 7 :milestone, 04:00, 0m
    section Windows
    W 00-03 · mean 6.33 :w1, 00:00, 3h
    W 01-04 · mean 5.67 :w2, 01:00, 3h
    W 02-05 · mean 6.67 :w3, 02:00, 3h
```

## How the code does it

```python
df['hopping_mean'] = df['value'].rolling(window='3h', min_periods=1).mean().shift(-1)
```

```mermaid
flowchart LR
    A[100 hourly readings<br/>values 1-9] --> B["rolling('3h').mean()<br/>row t = mean of t-2h, t-1h, t"]
    B --> C["shift(-1)<br/>row t = mean of t-1h, t, t+1h"]
    C --> D[hopping_mean column<br/>one window per 1h hop]
    D --> E[(output/hopping_mean.csv<br/>output/hopping_mean.png)]
```

- The data has one reading per hour, and the hop is 1 hour. So a rolling mean over 3h gives exactly one result per hopping window.
- `shift(-1)` puts each window's mean on its **middle** reading. Row `t` = mean of `t-1h`, `t`, `t+1h`.
- `min_periods=1` lets the first row use a part window (2 readings). The last row is `NaN`, because there is no next reading.

**Check.** `hopping_windows()` builds each window by hand (start every 1h, keep readings in `[start, start+3h)`, take the mean). The pandas result matches all 99 rows: `Pandas method matches hand-built windows: True`.

## Output

Run with `seed = 42`. Full output: [`output/run_log.txt`](output/run_log.txt). Full table: [`output/hopping_mean.csv`](output/hopping_mean.csv).

| timestamp | value | hopping_mean | window used |
|---|---|---|---|
| 2024-01-01 00:00 | 7 | 5.500 | 7, 4 (part window) |
| 2024-01-01 01:00 | 4 | 6.333 | 7, 4, 8 |
| 2024-01-01 02:00 | 8 | 5.667 | 4, 8, 5 |
| 2024-01-01 03:00 | 5 | 6.667 | 8, 5, 7 |
| 2024-01-01 04:00 | 7 | 5.000 | 5, 7, 3 |
| 2024-01-01 05:00 | 3 | 5.667 | 7, 3, 7 |
| … | … | … | … |
| 2024-01-05 01:00 | 6 | 5.667 | 8, 6, 3 |
| 2024-01-05 02:00 | 3 | 3.333 | 6, 3, 1 |
| 2024-01-05 03:00 | 1 | NaN | no next reading |

| | Raw readings | Hopping means |
|---|---|---|
| Count | 100 | 99 |
| Mean | 5.32 | 5.35 |
| Standard deviation | **2.64** | **1.42** |

**What this shows:** the mean stays about the same (5.3), but the spread drops by almost half (2.64 → 1.42). The window smooths out the noise of single readings. The orange line in the chart follows the trend, not the spikes. The stream processor can now send 1 summary per hour that covers 3 hours of data.

## Run it

Needs Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run python hopping_window.py                        # writes output/
uv run python original/Hoppingwindow_100periods.py     # the course file, as given
```

`hopping_window.py` is the course script with 3 small changes: a fixed seed (the original gives new random numbers each run), the full table instead of pandas' short view, and a saved PNG instead of `plt.show()`. The windowing line is the same.

## Files

```
hopping_window.py                        main script (course logic + check)
original/Hoppingwindow_100periods.py     course file, unchanged
output/run_log.txt                       full console output
output/hopping_mean.csv                  timestamp, value, hopping_mean
output/hopping_windows.csv               every window: start, end, count, mean
output/hopping_mean.png                  chart
```
