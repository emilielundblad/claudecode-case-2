# tech-stack.md — Finance Rapporterings-Agent
# BLG Case 2

## Runtime

| Komponent | Version | Bemærkning |
|-----------|---------|------------|
| Python | 3.11+ | Brug ikke 3.9 (mangler match-statements) |
| pandas | 2.2.x | Brug IKKE 1.x API'er |
| openpyxl | 3.1.x | Kun som motor via pandas |
| pytest | 7.x+ | Testframework |

## Installation

```bash
pip install pandas==2.2.3 openpyxl==3.1.5 pytest==7.4.0
# Eller:
pip install -r requirements.txt
```

## AI-tools i dette projekt

| Tool | Rolle |
|------|-------|
| Claude Code (CLI) | Primær: genererer, kører og debugger analyse.py |
| GitHub Copilot | Sekundær: hjælpefunktioner og type hints i VS Code |

**Workflow**: Claude Code til arkitektur og lange funktioner.
Copilot til inline komplettering af kendte mønstre.

## Hvad bruges IKKE og hvorfor

| Fravalgt | Brug i stedet | Årsag |
|----------|--------------|-------|
| openpyxl direkte | pandas | Renere API til analyse |
| xlrd | pandas + openpyxl | xlrd understøtter ikke .xlsx fra v2 |
| CSV output | Markdown | Bedre til menneskelig læsning |
| Jupyter Notebook | Python-script | Nemmere at automatisere og version-styre |

## Azure-integration (fremtidigt)

Når projektet skaleres til Azure:
- azure-identity 1.19+ (DefaultAzureCredential)
- microsoft-kiota-authentication-azure (Graph API)
- azure-storage-blob (Fabric OneLake adgang)

## Dokumentationslinks

- pandas docs: https://pandas.pydata.org/docs/
- Claude Code: https://docs.anthropic.com/en/docs/claude-code
- GitHub Copilot best practice: https://docs.github.com/en/copilot/get-started/best-practices
