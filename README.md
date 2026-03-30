# Case 2: Finance og Rapporterings-Agent

**Niveau:** Intermediate — kræver Python og terminal
**Platform:** Claude Code + Python
**Tid:** 45 min (inkl. øvelse)

## Hvad I bygger

Et Python-script der indlæser en budget-vs-actuals Excel-fil, finder outliers
og genererer en markdown-rapport klar til ledelsesopdatering.

## Kom i gang

```bash
# 1. Gå til case-mappen
cd case2-finance

# 2. Installer dependencies
pip install pandas openpyxl

# 3. Kør analysen
python src/analyse.py --input data/budget-vs-actuals.xlsx --output rapport.md

# 4. Åbn rapporten
cat rapport.md
```

## Brug Claude Code til at bygge det

```bash
claude
```

> "Læs CLAUDE.md og byg analyse.py trin for trin. Start med at parse Excel-filen."

## Filer i dette projekt

```
case2-finance/
├── README.md              ← denne fil
├── CLAUDE.md              ← Claude Code-hukommelse og regler
├── copilot-instructions.md
├── .github/
│   └── copilot-instructions.md
├── docs/
│   ├── AGENTS.md          ← agentens regler og outputformat
│   ├── SKILL.md           ← læringsmål
│   ├── architecture.md    ← systemdesign og dataflow
│   └── tech-stack.md      ← dependencies
├── data/
│   └── budget-vs-actuals.xlsx  ← anonymiseret testdata
└── src/
    └── analyse.py         ← byg dette script under øvelsen
```

## Outlier-definition

En post er en outlier hvis:
- Absolut afvigelse > DKK 100.000, ELLER
- Procentvis afvigelse > 15% fra budget

## Læringsmål

Efter denne case kan I:
- Bruge Claude Code til at bygge et fungerende Python-script
- Forstå Claude Code's Plan Mode og godkendelsesflow
- Forklare forskellen på at "prompte" og at "kode med AI"
