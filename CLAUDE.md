# CLAUDE.md — Finance og Rapporterings-Agent
# BLG Case 2 | Claude Code + Python

## Projektoversigt

Dette projekt analyserer budget-vs-actuals Excel-filer fra BLGs M365-miljø,
identificerer outliers og afvigelser, og genererer markdown-rapporter klar
til brug i ledelsesopdateringer.

## Tech stack

- Python 3.11+
- pandas 2.2.x (Excel-parsing og dataanalyse)
- openpyxl (Excel-motor, bruges VIA pandas — aldrig direkte)
- Markdown output (ikke HTML, ikke PDF i første version)

## Build og kørsel

```bash
pip install -r requirements.txt
python analyse.py --input data/budget_actuals.xlsx --output rapport.md
```

## Testkommando

```bash
pytest tests/ -v
```

## Projektstruktur

```
blg-finance-agent/
├── CLAUDE.md               ← denne fil
├── analyse.py              ← hovedscript
├── requirements.txt
├── data/
│   └── budget_actuals.xlsx ← testdata (anonymiseret)
├── tests/
│   └── test_analyse.py
└── output/
    └── rapport.md          ← genereret output
```

## Regler Claude SKAL følge

- Brug ALTID pandas til Excel-læsning: `pd.read_excel(..., engine='openpyxl')`
- Brug ALDRIG openpyxl direkte
- Credentials og filstier må ALDRIG hardkodes — brug altid argumenter eller env-vars
- Output er altid markdown — aldrig bare print-statements
- Kør altid `pytest tests/ -v` efter kodeændringer
- Brug `/clear` ved skift til ny analyse-opgave

## Outlier-definition (BLG-standard)

En afvigelse er en outlier hvis den opfylder ETT af disse kriterier:
- Absolutte afvigelse over DKK 100.000
- Procentvis afvigelse over 15% fra budget
- Begge, afhængigt af hvad der er mest relevant for posten

## Kendte begrænsninger i dette miljø

- Excel-filer med krypterede ark kan ikke læses — fjern kryptering inden analyse
- Fabric-forbindelsen er ikke konfigureret i dette projekt (se Case 5)
- Timeout ved filer over 50 MB — opsplit til delanalyser

## CLAUDE.md vedligeholdelse

Når Claude laver en fejl, sig: "opdater CLAUDE.md så dette ikke sker igen"
Hold filen under 80 linjer. Slet regler Claude allerede følger korrekt.

---
# Officielle referencer
# CLAUDE.md best practice: https://code.claude.com/docs/en/best-practices
# HumanLayer guide: https://www.humanlayer.dev/blog/writing-a-good-claude-md
