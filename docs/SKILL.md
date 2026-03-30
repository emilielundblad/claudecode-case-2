---
name: excel-rapport
description: >
  Brug dette når du skal analysere en Excel-fil med budget vs. actuals,
  identificere outliers og afvigelser, og generere en markdown-rapport.
  Inkluderer BLGs outlier-definition (15% / DKK 100k), standardrapport-
  format og kodekonventioner for pandas i BLG-miljøet.
  Brug også ved andre Excel-analyser der skal resultere i markdown-output.
---

# Excel-Rapport Skill — BLG Finance Standard

## Formål

Analyser budget-vs-actuals Excel og generer en struktureret markdown-rapport
med outlier-highlight og ledelsesvenlige kommentarer.

## Trin-for-trin process

1. **Læs Excel** med pandas:
   ```python
   df = pd.read_excel('data/budget_actuals.xlsx', engine='openpyxl')
   ```

2. **Beregn afvigelser**:
   ```python
   df['afvigelse_pct'] = (df['actuals'] - df['budget']) / df['budget'] * 100
   df['afvigelse_dkk'] = df['actuals'] - df['budget']
   ```

3. **Identificer outliers** (BLG-standard):
   ```python
   df['er_outlier'] = (
       (df['afvigelse_dkk'].abs() > 100_000) |
       (df['afvigelse_pct'].abs() > 15)
   )
   ```

4. **Generer markdown-rapport** med standardstruktur (se nedenfor)

5. **Gem output**: `output/YYYY-MM_rapport.md`

## Standardrapport-format

```markdown
# BLG Budget-Analyse — [Periode]
Genereret: [dato]

## Sammenfatning
- Antal poster analyseret: X
- Antal outliers identificeret: Y
- Total afvigelse: DKK Z

## Outliers

| Post | Budget (DKK) | Actuals (DKK) | Afvigelse % | Kommentar |
|------|-------------|--------------|------------|-----------|
| ...  | ...         | ...          | ...        | ...       |

## Øvrige poster (ingen outliers)
[tabel med normale poster]
```

## Regler

- Brug altid `engine='openpyxl'` i pd.read_excel
- Hardkod aldrig filstier — brug argumenter
- Kør pytest tests/ -v efter ændringer
- Output er altid markdown, aldrig print-statements

## Ressourcer

- [CLAUDE.md](../CLAUDE.md) — projektregler for Claude Code
- [copilot-instructions.md](../copilot-instructions.md) — Copilot-regler
- [architecture.md](../architecture.md) — systemdesign

---
# Officielle SKILL.md referencer
# GitHub Copilot Skills: https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/create-skills
# Claude Code Skills: https://docs.anthropic.com/en/docs/claude-code/skills
# Awesome Copilot Skills: https://github.com/github/awesome-copilot
