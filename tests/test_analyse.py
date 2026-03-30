"""
test_analyse.py — Enhedstests for BLG Finance Rapporterings-Agent
Kør med: pytest tests/ -v
"""
import tempfile
from pathlib import Path

import pandas as pd
import pytest

from src.analyse import (
    detect_outliers,
    generate_rapport,
    parse_number,
)


# ---------------------------------------------------------------------------
# parse_number
# ---------------------------------------------------------------------------

class TestParseNumber:
    def test_positive_with_thousands(self):
        assert parse_number("102.958.292") == 102_958_292.0

    def test_negative_parentheses(self):
        assert parse_number("(86.525.678)") == -86_525_678.0

    def test_small_positive(self):
        assert parse_number("768.919") == 768_919.0

    def test_small_negative_parentheses(self):
        assert parse_number("(383.751)") == -383_751.0

    def test_none_input(self):
        assert parse_number(None) is None

    def test_empty_string(self):
        assert parse_number("") is None

    def test_zero(self):
        assert parse_number("0") == 0.0

    def test_whitespace_stripped(self):
        assert parse_number("  (100.000)  ") == -100_000.0


# ---------------------------------------------------------------------------
# detect_outliers — BLG-standard: |delta| > 100k ELLER pct > 15%
# ---------------------------------------------------------------------------

def _make_df(rows: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(rows)


class TestDetectOutliers:
    def test_outlier_over_100k_absolute(self):
        df = _make_df([{"post": "Salg", "aktuel": 1_200_000, "forecast": 1_000_000, "delta": 200_000}])
        result = detect_outliers(df)
        assert result.iloc[0]["er_outlier"] == True

    def test_outlier_over_15pct(self):
        # 20% afvigelse — under 100k men over 15%
        df = _make_df([{"post": "Marketing", "aktuel": 120_000, "forecast": 100_000, "delta": 20_000}])
        result = detect_outliers(df)
        assert result.iloc[0]["er_outlier"] == True

    def test_no_outlier_within_both_thresholds(self):
        # 5% og < 100k — ikke outlier
        df = _make_df([{"post": "Leje", "aktuel": 52_500, "forecast": 50_000, "delta": 2_500}])
        result = detect_outliers(df)
        assert result.iloc[0]["er_outlier"] == False

    def test_outlier_negative_delta(self):
        # Omkostning der overskrider med -150k
        df = _make_df([{"post": "Drift", "aktuel": -1_150_000, "forecast": -1_000_000, "delta": -150_000}])
        result = detect_outliers(df)
        assert result.iloc[0]["er_outlier"] == True

    def test_pct_calculated_correctly(self):
        df = _make_df([{"post": "X", "aktuel": 115_000, "forecast": 100_000, "delta": 15_000}])
        result = detect_outliers(df)
        assert result.iloc[0]["afvigelse_pct"] == pytest.approx(15.0)

    def test_zero_forecast_no_division_error(self):
        df = _make_df([{"post": "Y", "aktuel": 50_000, "forecast": 0, "delta": 50_000}])
        result = detect_outliers(df)
        assert result.iloc[0]["afvigelse_pct"] == 0.0

    def test_multiple_rows_mixed(self):
        df = _make_df([
            {"post": "Omsætning", "aktuel": 10_000_000, "forecast": 9_000_000, "delta": 1_000_000},
            {"post": "Leje",      "aktuel":     50_000,  "forecast":    48_000, "delta":     2_000},
        ])
        result = detect_outliers(df)
        assert result.iloc[0]["er_outlier"] == True
        assert result.iloc[1]["er_outlier"] == False

    def test_outlier_grund_contains_dkk(self):
        df = _make_df([{"post": "A", "aktuel": 1_200_000, "forecast": 1_000_000, "delta": 200_000}])
        result = detect_outliers(df)
        assert "DKK" in result.iloc[0]["outlier_grund"]

    def test_outlier_grund_contains_pct(self):
        df = _make_df([{"post": "B", "aktuel": 120_000, "forecast": 100_000, "delta": 20_000}])
        result = detect_outliers(df)
        assert "%" in result.iloc[0]["outlier_grund"]

    def test_no_outlier_grund_is_dash(self):
        df = _make_df([{"post": "C", "aktuel": 52_000, "forecast": 50_000, "delta": 2_000}])
        result = detect_outliers(df)
        assert result.iloc[0]["outlier_grund"] == "-"


# ---------------------------------------------------------------------------
# generate_rapport
# ---------------------------------------------------------------------------

class TestGenerateRapport:
    def _sample_df(self):
        df = _make_df([
            {"post": "Omsætning i alt",    "aktuel": 10_000_000, "forecast": 9_000_000, "delta":  1_000_000},
            {"post": "Personaleomkostn.",  "aktuel":    500_000,  "forecast":   490_000, "delta":     10_000},
        ])
        return detect_outliers(df)

    def test_creates_file(self):
        df = self._sample_df()
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "rapport.md")
            generate_rapport(df, out, {"periode": "December 2025", "entity": "Group", "filename": "test.pdf"})
            assert Path(out).exists()

    def test_output_is_utf8(self):
        df = self._sample_df()
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "rapport.md")
            generate_rapport(df, out, {"periode": "December 2025", "entity": "Group", "filename": "test.pdf"})
            content = Path(out).read_text(encoding="utf-8")
            assert "BLG Finance Rapport" in content

    def test_outlier_appears_in_rapport(self):
        df = self._sample_df()
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "rapport.md")
            generate_rapport(df, out, {"periode": "December 2025", "entity": "Group", "filename": "test.pdf"})
            content = Path(out).read_text(encoding="utf-8")
            assert "Omsætning i alt" in content

    def test_periode_in_rapport(self):
        df = self._sample_df()
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "rapport.md")
            generate_rapport(df, out, {"periode": "December 2025", "entity": "Group", "filename": "test.pdf"})
            content = Path(out).read_text(encoding="utf-8")
            assert "December 2025" in content

    def test_creates_parent_dirs(self):
        df = self._sample_df()
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "nested" / "dir" / "rapport.md")
            generate_rapport(df, out, {"periode": "X", "entity": "Group", "filename": "x.pdf"})
            assert Path(out).exists()

    def test_no_outliers_shows_placeholder(self):
        df = _make_df([{"post": "Leje", "aktuel": 50_000, "forecast": 49_000, "delta": 1_000}])
        df = detect_outliers(df)
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "rapport.md")
            generate_rapport(df, out, {"periode": "X", "entity": "Group", "filename": "x.pdf"})
            content = Path(out).read_text(encoding="utf-8")
            assert "Ingen outliers identificeret" in content
