---
# spec.md — Case 2: Finance og Rapporterings-Agent
# BLG Vibe Coding Kursus
---

## Case-beskrivelse

**Navn:** Finance Rapporterings-Agent
**Niveau:** Intermediate — kræver Python og terminal
**Platform:** Claude Code CLI + Python (pandas)
**Tidsramme:** 45 min inkl. demo
**Ansvarlig:** Emilie / kursusinstruktør

---

## Problem (Cases før koncepter)

BLG modtager månedlige budget-vs-actuals Excel-filer. I dag gennemsøges disse manuelt
for afvigelser over tærsklen. Processen er:
- Tidskrævende (30-60 min per rapport)
- Subjektiv (hvad "tæller" som en afvigelse?)
- Ikke reproducerbar (ny person = ny fortolkning)

Claude Code kan bygge et Python-script der automatiserer outlier-detektion med BLGs egne
tærskelregler og genererer en klar markdown-rapport til ledelsen.

---

## Hvad deltagerne bygger

Et Python-script (`src/analyse.py`) der:
1. Indlæser `data/budget_actuals.xlsx`
2. Beregner afvigelse (absolut og procent) per budgetpost
3. Markerer outliers: absolut > DKK 100.000 ELLER procent > 15%
4. Skriver `output/rapport_[dato].md` med tabel over outliers og samlet vurdering

---

## Læringsmål

Efter denne case kan deltagerne:
- Starte Claude Code CLI og bruge Plan Mode
- Formulere et teknisk krav som en Claude Code-prompt
- Forstå forskellen på Claude Code (autonom) og Copilot (completion)
- Debugge et Python-script med Claude Codes hjælp
- Forklare hvornår pandas er bedre end openpyxl direkte

---

## Forudsætninger

| Krav | Detaljer |
|------|---------|
| Python 3.11+ installeret | `python --version` i terminal |
| Claude Code CLI | `npm install -g @anthropic-ai/claude-code` |
| VS Code | Med Python-extension |
| pandas + openpyxl | `pip install pandas openpyxl` |

---

## BLG Outlier-standard

Afvigelse er outlier hvis:
- Absolut afvigelse > DKK 100.000 **eller**
- Procentafvigelse > 15% fra budget

Begge kriterier er "eller" (ikke "og").

---

## Filer i denne case

```
case2-finance/
├── spec.md              ← denne fil
├── CLAUDE.md            ← Claude Code projekthukommelse
├── copilot-instructions.md ← GitHub Copilot instruktioner
├── docs/
│   ├── AGENTS.md        ← agentens regler
│   ├── SKILL.md         ← skill-definition
│   ├── architecture.md  ← dataflow
│   └── tech-stack.md    ← Python-stack
├── src/                 ← deltagerne bygger her
└── data/
    └── budget_actuals.xlsx
```

---

## Succeskriterier

Øvelsen er bestået når:
- [ ] `analyse.py` kører uden fejl på testdata
- [ ] Rapporten indeholder mindst 1 outlier fra testdataene
- [ ] Scriptet bruger `pd.read_excel(..., engine='openpyxl')` — ikke direkte openpyxl-import
- [ ] Output er en markdown-fil, ikke bare terminal-print

---

## Instruktørnote

Vis Plan Mode tydeligt: `Shift+Tab` to gange i Claude Code.
Lad Claude lave planen — diskutér den med holdet inden I siger "ja".
Pointe: "Claude Code planlægger. Copilot udfylder."
