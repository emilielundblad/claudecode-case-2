# architecture.md — Finance Rapporterings-Agent
# BLG Case 2

## Systemarkitektur

```
M365 / SharePoint / OneDrive
    │
    │  Manuel download til lokal mappe (kursusdagen)
    │  (Næste skridt: Microsoft Graph API automation)
    ▼
data/budget_actuals.xlsx
    │
    ▼
analyse.py  (Claude Code genererer og kører dette)
    │
    ├── pd.read_excel()       ← pandas læser Excel
    ├── outlier_detection()   ← BLGs tærskelregler (15% / DKK 100k)
    ├── format_rapport()      ← struktureret markdown-output
    │
    ▼
output/rapport.md
    │
    ▼
Copy-paste til PowerPoint / Teams-besked / email
```

## Lag og ansvar

**Datalaget** (data/): Kun Excel-filer. Ingen forretningslogik her.
Filer navngives: YYYY-MM_budget_actuals.xlsx

**Analyselaget** (analyse.py): Al forretningslogik.
Outlier-detection, aggregering, formatering.
Ingen direkte I/O undtagen læsning af input og skrivning af output.

**Outputlaget** (output/): Markdown-rapporter.
Navngives: YYYY-MM_rapport.md
Overskrives ikke — nye analyser gemmes med ny dato.

## Kendte begrænsninger

- Manuel datahentning fra M365 (automatisering er næste skridt)
- Kun én Excel-fil per kørsel i første version
- Ingen historisk sammenligningsfunktion endnu

## Skaleringssti

1. Microsoft Graph API → automatisk download fra SharePoint
2. Azure Functions → tidsplanlagt kørsel
3. Fabric integration → live data i stedet for Excel-eksport

## Designbeslutninger

**Valg af markdown**: Foretrækkes frem for direkte Excel-output fordi
markdown er copy-paste venligt til Teams, email og PowerPoint.

**Ingen direkte openpyxl**: pandas håndterer Excel bedre end råt openpyxl
til analyse-use cases og giver renere fejlbeskeder.
