# Counterfactual-Probing-System (CPS)

Lauffaehiges Software-Artefakt fuer die Bachelorarbeit: *Counterfactual Probing zur Explikation impliziter Stakeholder-Annahmen in LLM-basierten Requirements-Elicitation-Interviews*.

## Zwei Betriebsmodi

| Modus | Zweck | Start |
|-------|-------|-------|
| **Modus 1: Interaktiv** | Chat-Interface fuer echte Stakeholder-Interviews | `streamlit run app.py` |
| **Modus 2: Automatisiert** | Batch-Evaluation mit Simulated Expert (n=100) | `python run_evaluation.py` |

Beide Modi nutzen dasselbe CPM-Kernmodul (Context Memory Manager + Counterfactual Generator + Quality Filter).

## Architektur

```
┌─────────────────────────────────────────────┐
│          Interface-Schicht                   │
│  Modus 1: Streamlit Chat-UI                 │
│  Modus 2: Batch-Runner                      │
└──────────────────┬──────────────────────────┘
                   ▼
┌─────────────────────────────────────────────┐
│          Agenten-Schicht                     │
│  Interview-Agent | Simulated Expert (Mod.2)  │
└──────────────────┬──────────────────────────┘
                   ▼
┌─────────────────────────────────────────────┐
│   Counterfactual-Probing-Modul (CPM)         │
│   Context Memory → CF Generator → Q-Filter   │
│                    PASS → CF-Probe            │
│                    FAIL → Standard-Follow-up  │
└─────────────────────────────────────────────┘
```

## Setup

```bash
# 1. Python-Umgebung
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. API-Key
cp .env.example .env
# .env editieren: OPENAI_API_KEY=sk-...

# 3a. Interaktives Interview starten (Modus 1)
streamlit run app.py

# 3b. Batch-Evaluation starten (Modus 2)
python run_evaluation.py
```

## Projektstruktur

```
src/
├── core/                       # Schicht 3: CPM-Kernmodul
│   ├── prompts.py              # Alle Prompt-Templates
│   ├── context_memory.py       # Context Memory Manager
│   ├── counterfactual_generator.py  # CF-Generator
│   └── quality_filter.py       # Question Quality Filter
├── agents/                     # Schicht 2: Agenten
│   ├── interview_agent.py      # Interview-Agent (beide Modi)
│   └── simulated_expert.py     # Simulated Expert (nur Modus 2)
├── evaluation/                 # Batch-Infrastruktur
│   ├── batch_runner.py         # Szenarien x Seeds x Conditions
│   ├── baseline_agent.py       # LLMREI-Baseline
│   └── logger.py               # JSON-Turn-Logger
└── utils/
    ├── llm_client.py           # OpenAI-API Wrapper
    └── config_loader.py        # YAML-Config
```

## Konfiguration

Alle Parameter in `config.yaml`:

| Parameter | CPM | Simulated Expert | Baseline |
|-----------|-----|-------------------|----------|
| Modell | gpt-4o-2024-11-20 | gpt-4o-2024-11-20 | gpt-4o-2024-11-20 |
| Temperatur | 0.3 | 0.7 | 0.3 |
| Max Tokens | 150 | 300 | 150 |
| Seed | konfigurierbar | konfigurierbar | konfigurierbar |

## Szenarien-Datensaetze

In `data/scenarios/` als JSON:
- `ski_resort.json` — Skigebiet-Buchungssystem (LLMREI Replication Package)
- `hair_salon.json` — Friseur-Terminbuchung (LLMREI Replication Package)

Jedes Szenario enthaelt: Rolle, Beschreibung, Eroeffnungsaussage, explizite Requirements (Ground Truth), implizite Annahmen (Ground Truth).

## Reproduzierbarkeit

- Feste Seeds pro Experimental-Run
- Modellversion gepinnt (`gpt-4o-2024-11-20`)
- Alle Turns vollstaendig als JSON geloggt
- Konfiguration versioniert in `config.yaml`
