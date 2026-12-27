"""Analyze station-level environmental observations from a CSV file.

The bundled input is simulated. The alert threshold is an exercise setting,
not an official air-quality classification.
"""

import argparse
import json
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {"date", "station", "pm25", "temperature_c", "humidity_pct"}


def clean_observations(input_path: Path) -> tuple[pd.DataFrame, dict]:
    """Validate and clean observations, returning the data and an audit log."""
    raw = pd.read_csv(input_path, encoding="utf-8-sig", dtype={"date": "string", "station": "string"})
    missing_columns = REQUIRED - set(raw.columns)
    if missing_columns:
        raise ValueError(f"Missing input columns: {sorted(missing_columns)}")

    frame = raw.copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame["station"] = frame["station"].astype("string").str.strip()
    invalid_keys = int((frame["date"].isna() | frame["station"].isna() | frame["station"].eq("")).fillna(True).sum())
    frame = frame.dropna(subset=["date", "station"])
    frame = frame[frame["station"] != ""].copy()
    frame = frame.sort_values(["station", "date"], kind="stable")
    duplicate_rows = int(frame.duplicated(subset=["station", "date"]).sum())
    frame = frame.drop_duplicates(subset=["station", "date"], keep="first").copy()

    for column in ("pm25", "temperature_c", "humidity_pct"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    negative_pm25 = int((frame["pm25"] < 0).sum())
    bad_humidity = int(((frame["humidity_pct"] < 0) | (frame["humidity_pct"] > 100)).sum())
    frame.loc[frame["pm25"] < 0, "pm25"] = np.nan
    frame.loc[(frame["humidity_pct"] < 0) | (frame["humidity_pct"] > 100), "humidity_pct"] = np.nan
    missing_pm25 = int(frame["pm25"].isna().sum())
    missing_temperature = int(frame["temperature_c"].isna().sum())
    missing_humidity = int(frame["humidity_pct"].isna().sum())

    frame["pm25"] = frame.groupby("station")["pm25"].transform(
        lambda values: values.interpolate(method="linear", limit_area="inside")
    )
    unresolved_pm25 = int(frame["pm25"].isna().sum())
    for column in ("temperature_c", "humidity_pct"):
        frame[column] = frame[column].fillna(frame.groupby("station")[column].transform("median"))
    unresolved = int(frame[["pm25", "temperature_c", "humidity_pct"]].isna().any(axis=1).sum())
    frame = frame.dropna(subset=["pm25", "temperature_c", "humidity_pct"]).reset_index(drop=True)

    audit = {
        "raw_rows": int(len(raw)),
        "invalid_date_or_station_rows": invalid_keys,
        "duplicate_station_dates": duplicate_rows,
        "negative_pm25_values": negative_pm25,
        "out_of_range_humidity_values": bad_humidity,
        "missing_pm25_values_filled": missing_pm25 - unresolved_pm25,
        "missing_temperature_values": missing_temperature,
        "missing_humidity_values": missing_humidity,
        "unresolved_rows_removed": unresolved,
        "clean_rows": int(len(frame)),
    }
    return frame, audit


def make_trend_svg(daily: pd.DataFrame, destination: Path) -> None:
    """Write a dependency-free vector chart of daily mean PM2.5 values."""
    if daily.empty:
        raise ValueError("Cannot chart empty daily data")
    width, height = 900, 420
    left, right, top, bottom = 78, 840, 65, 340
    ceiling = max(10, int(np.ceil(daily["mean_pm25"].max() / 10) * 10))
    count = len(daily)
    x_at = lambda index: left + (right - left) * index / max(1, count - 1)
    y_at = lambda value: bottom - (bottom - top) * value / ceiling
    values = daily["mean_pm25"].tolist()
    points = " ".join(f"{x_at(i):.1f},{y_at(value):.1f}" for i, value in enumerate(values))

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="Daily average PM2.5 trend in simulated data">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="450" y="34" text-anchor="middle" font-family="Arial" font-size="21" fill="#203040">Simulated daily mean PM2.5</text>',
    ]
    for tick in range(0, ceiling + 1, 10):
        y = y_at(tick)
        parts += [
            f'<line x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}" stroke="#e2e8ee"/>',
            f'<text x="{left - 12}" y="{y + 5:.1f}" text-anchor="end" font-family="Arial" font-size="13">{tick}</text>',
        ]
    for i, row in daily.reset_index(drop=True).iterrows():
        x = x_at(i)
        date_label = escape(str(row["date"])[5:])
        parts.append(f'<text x="{x:.1f}" y="{bottom + 27}" text-anchor="middle" font-family="Arial" font-size="13">{date_label}</text>')
    parts.append(f'<polyline points="{points}" fill="none" stroke="#2878b5" stroke-width="3"/>')
    for i, value in enumerate(values):
        parts.append(f'<circle cx="{x_at(i):.1f}" cy="{y_at(value):.1f}" r="5" fill="#2878b5"/>')
    parts += [
        '<text x="450" y="402" text-anchor="middle" font-family="Arial" font-size="13" fill="#52606d">Date (2026-01)</text>',
        '<text x="17" y="205" transform="rotate(-90 17 205)" text-anchor="middle" font-family="Arial" font-size="13" fill="#52606d">µg/m³</text>',
        '</svg>',
    ]
    destination.write_text("\n".join(parts), encoding="utf-8")


def analyze(input_path: Path, output_dir: Path, alert_threshold: float = 35.0) -> dict:
    """Clean data, compute summaries, and write files for review."""
    if alert_threshold < 0:
        raise ValueError("Alert threshold must be nonnegative")
    output_dir.mkdir(parents=True, exist_ok=True)
    frame, audit = clean_observations(input_path)
    if frame.empty:
        raise ValueError("No valid observations remain after cleaning")
    frame["alert"] = frame["pm25"] > alert_threshold

    daily = frame.groupby("date", as_index=False).agg(
        mean_pm25=("pm25", "mean"),
        max_pm25=("pm25", "max"),
        station_count=("station", "nunique"),
        alert_count=("alert", "sum"),
    )
    station = frame.groupby("station", as_index=False).agg(
        observation_count=("pm25", "size"),
        mean_pm25=("pm25", "mean"),
        max_pm25=("pm25", "max"),
        alert_count=("alert", "sum"),
    )
    peak = daily.loc[daily["mean_pm25"].idxmax()]
    summary = {
        "data_note": "Simulated teaching data; not real monitoring or an official quality classification",
        "alert_threshold_ug_m3": float(alert_threshold),
        "audit": audit,
        "station_count": int(frame["station"].nunique()),
        "date_count": int(frame["date"].nunique()),
        "alert_observations": int(frame["alert"].sum()),
        "peak_daily_mean_date": peak["date"].strftime("%Y-%m-%d"),
        "peak_daily_mean_pm25": round(float(peak["mean_pm25"]), 2),
    }

    frame["date"] = frame["date"].dt.strftime("%Y-%m-%d")
    daily["date"] = daily["date"].dt.strftime("%Y-%m-%d")
    for result in (daily, station):
        for column in ("mean_pm25", "max_pm25"):
            result[column] = result[column].round(2)
    frame.to_csv(output_dir / "cleaned_observations.csv", index=False, encoding="utf-8-sig")
    daily.to_csv(output_dir / "daily_summary.csv", index=False, encoding="utf-8-sig")
    station.to_csv(output_dir / "station_summary.csv", index=False, encoding="utf-8-sig")
    frame.loc[frame["alert"]].to_csv(output_dir / "alert_observations.csv", index=False, encoding="utf-8-sig")
    (output_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    make_trend_svg(daily, output_dir / "daily_pm25_trend.svg")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=PROJECT_ROOT / "data" / "simulated_environment.csv")
    parser.add_argument("--output", type=Path, default=PROJECT_ROOT / "results")
    parser.add_argument("--alert-threshold", type=float, default=35.0)
    args = parser.parse_args()
    print(json.dumps(analyze(args.input, args.output, args.alert_threshold), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
