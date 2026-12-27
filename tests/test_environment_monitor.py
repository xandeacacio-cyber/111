import json
import tempfile
import unittest
from pathlib import Path

from src.environment_monitor import PROJECT_ROOT, analyze, clean_observations


class EnvironmentMonitorTests(unittest.TestCase):
    def test_sample_analysis_outputs_consistent_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            summary = analyze(PROJECT_ROOT / "data" / "simulated_environment.csv", output)
            self.assertEqual(summary["audit"]["raw_rows"], 22)
            self.assertEqual(summary["audit"]["duplicate_station_dates"], 1)
            self.assertEqual(summary["audit"]["clean_rows"], 21)
            self.assertEqual(summary["station_count"], 3)
            self.assertEqual(summary["date_count"], 7)
            self.assertEqual(summary["alert_observations"], 5)
            self.assertEqual(summary["peak_daily_mean_date"], "2026-01-05")
            self.assertEqual(summary["peak_daily_mean_pm25"], 35.33)
            self.assertTrue((output / "daily_pm25_trend.svg").exists())
            self.assertEqual(json.loads((output / "summary.json").read_text())["alert_observations"], 5)

    def test_missing_values_and_invalid_threshold(self):
        frame, audit = clean_observations(PROJECT_ROOT / "data" / "simulated_environment.csv")
        self.assertEqual(audit["negative_pm25_values"], 1)
        self.assertEqual(audit["out_of_range_humidity_values"], 1)
        north_day_four = frame[(frame["station"] == "North") & (frame["date"].dt.day == 4)]
        self.assertEqual(float(north_day_four.iloc[0]["pm25"]), 32.5)
        south_day_two = frame[(frame["station"] == "South") & (frame["date"].dt.day == 2)]
        self.assertEqual(float(south_day_two.iloc[0]["pm25"]), 17.5)
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                analyze(PROJECT_ROOT / "data" / "simulated_environment.csv", Path(directory), -1)


if __name__ == "__main__":
    unittest.main()
