---
# .github/copilot-instructions.md — Finance Rapporterings-Agent
# BLG Case 2 | GitHub Copilot Business
---

## Projektkontekst

Dette er et Python-projekt der analyserer budget-vs-actuals Excel-filer
fra BLGs M365-miljø og genererer markdown-rapporter til ledelsen.

## Tech stack

- Python 3.11+
- pandas 2.2.x til al Excel-håndtering
- openpyxl som motor VIA pandas (aldrig direkte import af openpyxl)
- Azure cloud-miljø (BLG-tenant)

## Absolutte sikkerhedsregler

- Commit ALDRIG credentials, API-nøgler, adgangskoder eller persondata
- Hardkod ALDRIG filstier — brug argumenter eller environment variables
- Log ALDRIG personfølsomme data (navne, CPR, løn)

## Koderegler

- Brug pandas til al Excel-læsning: pd.read_excel(..., engine='openpyxl')
- Output er altid markdown-filer, aldrig bare print-statements
- Funktioner skal have type hints og docstrings
- Fejlhåndtering: brug altid try/except ved filoperationer

## BLG Outlier-standard

Afvigelse er outlier hvis: absolut > DKK 100.000 ELLER procent > 15% fra budget

## Hvad Copilot IKKE skal foreslå

- Direkte brug af openpyxl (brug pandas i stedet)
- Hardkodede filstier eller credentials
- Print-baseret output (brug markdown-filer)
- Kode der opretter forbindelse til eksterne systemer uden eksplicit anmodning

---
# Officielle referencer for copilot-instructions.md
# GitHub Docs: https://docs.github.com/copilot/customizing-copilot/adding-custom-instructions-for-github-copilot
# GitHub Blog — 5 tips: https://github.blog/ai-and-ml/github-copilot/5-tips-for-writing-better-custom-instructions-for-copilot/
