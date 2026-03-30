#!/usr/bin/env python3
"""
analyse.py — BLG Finance Rapporterings-Agent
Analyserer BLG månedlige P&L PDF-rapporter og genererer markdown-rapport med outliers.

Brug:
    python src/analyse.py --input "data/Blue Logistics Group December 2025.pdf" \
                          --output output/rapport.md
"""
import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import pdfplumber

# Rækker der springes over (procent-rækker uden DKK-værdier)
_SKIP_LABELS = {"dækningsgrad", "ebitda margin"}

# Marker for start af balanceopgørelse — stop P&L-parsing her
_BALANCE_SHEET_MARKER = "anlægsaktiver"

# Fallback kolonnepositioner (x-koordinater) hvis header ikke detekteres
_DEFAULT_COL_BOUNDS = {
    "aktuel":   (182, 243),
    "forecast": (243, 314),
    "delta":    (314, 367),
}


# ---------------------------------------------------------------------------
# Argument parsing
# ---------------------------------------------------------------------------

def parse_args(argv=None):
    p = argparse.ArgumentParser(
        description="BLG Finance Rapport: analyser P&L PDF og identificer outliers."
    )
    p.add_argument("--input",  required=True, help="Sti til PDF-fil")
    p.add_argument("--output", required=True, help="Sti til output markdown-fil")
    p.add_argument(
        "--entity",
        choices=["group", "moderselskab"],
        default="group",
        help="Enhed der analyseres: group (side 1) eller moderselskab (side 2)",
    )
    return p.parse_args(argv)


# ---------------------------------------------------------------------------
# Tal-parsing
# ---------------------------------------------------------------------------

def parse_number(text: str) -> float | None:
    """Konverterer dansk regnskabsformat til float.

    Eksempler:
        '102.958.292'   ->  102958292.0
        '(86.525.678)'  -> -86525678.0
        '768.919'       ->    768919.0
    """
    if not text:
        return None
    t = text.strip()
    negative = t.startswith("(") and t.endswith(")")
    t = t.strip("()")
    t = t.replace(".", "")  # fjern tusindtals-separator
    try:
        val = float(t)
        return -val if negative else val
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# PDF-parsing hjælpefunktioner
# ---------------------------------------------------------------------------

def _group_words_by_row(words: list[dict], y_tol: float = 2.5) -> list[list[dict]]:
    """Gruppér ord efter top-koordinat — samme y-koordinat = samme tabelrække."""
    if not words:
        return []
    rows: list[list[dict]] = []
    current_row: list[dict] = [words[0]]
    current_top = words[0]["top"]

    for w in words[1:]:
        if abs(w["top"] - current_top) <= y_tol:
            current_row.append(w)
        else:
            rows.append(current_row)
            current_row = [w]
            current_top = w["top"]
    rows.append(current_row)
    return rows


def _find_col_bounds(rows: list[list[dict]]) -> dict:
    """Detektér kolonnepositioner dynamisk fra header-rækken ('Aktuel', 'Forecast', '∆')."""
    for row in rows:
        texts = [w["text"] for w in row]
        if "Aktuel" in texts and "Forecast" in texts and "∆" in texts:
            aktuel_x   = next(w["x0"] for w in row if w["text"] == "Aktuel")
            forecast_x = next(w["x0"] for w in row if w["text"] == "Forecast")
            delta_words = [w for w in row if w["text"] == "∆"]
            delta_x    = delta_words[0]["x0"]
            next_col_x = delta_words[1]["x0"] if len(delta_words) >= 2 else delta_x + 55
            return {
                "aktuel":   (aktuel_x - 5,    forecast_x - 1),
                "forecast": (forecast_x - 5,  delta_x - 1),
                "delta":    (delta_x - 5,      next_col_x - 1),
            }
    return _DEFAULT_COL_BOUNDS


# ---------------------------------------------------------------------------
# Hoved-parsing: PDF -> DataFrame
# ---------------------------------------------------------------------------

def extract_pl_table(pdf_path: str, page_index: int = 0) -> pd.DataFrame:
    """Udtrækker månedlig P&L-tabel fra PDF-side og returnerer DataFrame.

    Kolonner i output: post, aktuel, forecast, delta
    """
    with pdfplumber.open(pdf_path) as pdf:
        if page_index >= len(pdf.pages):
            raise ValueError(
                f"PDF har kun {len(pdf.pages)} side(r) — kan ikke hente side {page_index + 1}."
            )
        page = pdf.pages[page_index]
        words = page.extract_words(x_tolerance=3, y_tolerance=3)

    rows = _group_words_by_row(words, y_tol=2.5)
    col_bounds = _find_col_bounds(rows)

    post_xmax     = col_bounds["aktuel"][0]
    aktuel_range  = col_bounds["aktuel"]
    fc_range      = col_bounds["forecast"]
    delta_range   = col_bounds["delta"]

    records = []
    in_pl_section = False

    for row in rows:
        post_words     = [w["text"] for w in row if w["x0"] < post_xmax]
        aktuel_words   = [w["text"] for w in row if aktuel_range[0] <= w["x0"] < aktuel_range[1]]
        fc_words       = [w["text"] for w in row if fc_range[0]     <= w["x0"] < fc_range[1]]
        delta_words_r  = [w["text"] for w in row if delta_range[0]  <= w["x0"] < delta_range[1]]

        post_text = " ".join(post_words).strip()
        if not post_text:
            continue

        # Start P&L-sektion ved "Omsætning"
        if "omsætning" in post_text.lower():
            in_pl_section = True

        # Stop ved balanceopgørelse
        if post_text.lower().startswith(_BALANCE_SHEET_MARKER):
            break

        if not in_pl_section:
            continue

        # Spring procent-rækker over
        if any(k in post_text.lower() for k in _SKIP_LABELS):
            continue

        aktuel   = parse_number(aktuel_words[0]  if aktuel_words  else None)
        forecast = parse_number(fc_words[0]      if fc_words      else None)
        delta    = parse_number(delta_words_r[0] if delta_words_r else None)

        if aktuel is None or forecast is None:
            continue

        records.append({
            "post":     post_text,
            "aktuel":   aktuel,
            "forecast": forecast,
            "delta":    delta if delta is not None else (aktuel - forecast),
        })

    if not records:
        raise ValueError(
            f"Ingen P&L-data fundet i '{pdf_path}' (side {page_index + 1}). "
            "Tjek at filen er en BLG månedlig rapport."
        )

    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# Outlier-detektion (BLG-standard)
# ---------------------------------------------------------------------------

def detect_outliers(df: pd.DataFrame) -> pd.DataFrame:
    """Markerer outliers efter BLG-standard:
    absolut afvigelse > DKK 100.000 ELLER procentvis afvigelse > 15%.
    """
    df = df.copy()
    df["afvigelse_dkk"] = df["delta"]
    df["afvigelse_pct"] = df.apply(
        lambda r: abs(r["delta"]) / abs(r["forecast"]) * 100 if r["forecast"] != 0 else 0.0,
        axis=1,
    )
    over_dkk = df["afvigelse_dkk"].abs() > 100_000
    over_pct  = df["afvigelse_pct"] > 15

    df["er_outlier"] = over_dkk | over_pct

    def _grund(row):
        parts = []
        if abs(row["afvigelse_dkk"]) > 100_000:
            parts.append(f"DKK {row['afvigelse_dkk']:,.0f}".replace(",", "."))
        if row["afvigelse_pct"] > 15:
            parts.append(f"{row['afvigelse_pct']:.1f}%")
        return " / ".join(parts) if parts else "-"

    df["outlier_grund"] = df.apply(_grund, axis=1)
    return df


# ---------------------------------------------------------------------------
# Rapport-generering
# ---------------------------------------------------------------------------

def _fmt(val: float) -> str:
    """Formatér tal med dansk tusindtals-separator."""
    return f"{val:,.0f}".replace(",", ".")


def _vurdering(delta: float) -> str:
    return "Højere end forecast" if delta > 0 else "Lavere end forecast"


def generate_rapport(df: pd.DataFrame, output_path: str, meta: dict) -> None:
    """Skriver markdown-rapport til output_path."""
    outliers = df[df["er_outlier"]].reset_index(drop=True)
    normale  = df[~df["er_outlier"]].reset_index(drop=True)

    total_aktuel   = df["aktuel"].sum()
    total_forecast = df["forecast"].sum()
    total_delta    = df["delta"].sum()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    lines = [
        f"# BLG Finance Rapport — {meta.get('periode', 'Ukendt periode')}",
        f"Genereret: {now}  ",
        f"Enhed: {meta.get('entity', 'Group')}",
        "",
        "## Sammenfatning",
        f"- Antal poster analyseret: {len(df)}",
        f"- Antal outliers identificeret: {len(outliers)}",
        f"- Samlet afvigelse (aktuel vs. forecast): DKK {_fmt(total_delta)}",
        "",
        "## Outliers (afvigelse > DKK 100.000 eller > 15%)",
        "",
    ]

    if outliers.empty:
        lines.append("_Ingen outliers identificeret._")
    else:
        lines += [
            "| Post | Aktuel (DKK) | Forecast (DKK) | Afvigelse (DKK) | Afvigelse (%) | Vurdering |",
            "|------|-------------|---------------|----------------|--------------|-----------|",
        ]
        for _, row in outliers.iterrows():
            lines.append(
                f"| {row['post']} "
                f"| {_fmt(row['aktuel'])} "
                f"| {_fmt(row['forecast'])} "
                f"| {_fmt(row['afvigelse_dkk'])} "
                f"| {row['afvigelse_pct']:.1f}% "
                f"| {_vurdering(row['delta'])} |"
            )

    lines += [
        "",
        "## Øvrige poster (ingen outliers)",
        "",
    ]
    if normale.empty:
        lines.append("_Alle poster er outliers._")
    else:
        lines += [
            "| Post | Aktuel (DKK) | Forecast (DKK) | Afvigelse (DKK) | Afvigelse (%) |",
            "|------|-------------|---------------|----------------|--------------|",
        ]
        for _, row in normale.iterrows():
            lines.append(
                f"| {row['post']} "
                f"| {_fmt(row['aktuel'])} "
                f"| {_fmt(row['forecast'])} "
                f"| {_fmt(row['afvigelse_dkk'])} "
                f"| {row['afvigelse_pct']:.1f}% |"
            )

    lines += [
        "",
        "## Samlede nøgletal",
        f"- Total aktuel: DKK {_fmt(total_aktuel)}",
        f"- Total forecast: DKK {_fmt(total_forecast)}",
        f"- Samlet afvigelse: DKK {_fmt(total_delta)}",
        "",
        "## Datagrundlag",
        f"- Fil: {meta.get('filename', 'ukendt')}",
        f"- Analyseret: {now}",
        "- Outlier-definition: |afvigelse| > DKK 100.000 ELLER > 15% af forecast",
    ]

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    args = parse_args()
    page_index = 0 if args.entity == "group" else 1

    try:
        df = extract_pl_table(args.input, page_index=page_index)
        df = detect_outliers(df)

        pdf_name = Path(args.input).name
        periode = re.sub(
            r"Blue Logistics Group\s*(?:inkl\. koncern\s*)?|\.pdf$",
            "", pdf_name, flags=re.IGNORECASE,
        ).strip()
        if not periode:
            periode = pdf_name

        meta = {
            "periode":  periode,
            "entity":   args.entity.capitalize(),
            "filename": pdf_name,
        }

        generate_rapport(df, args.output, meta)
        print(f"Rapport skrevet til: {args.output}")
        print(f"Outliers fundet: {df['er_outlier'].sum()} / {len(df)} poster")
        sys.exit(0)

    except Exception as exc:
        print(f"FEJL: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
