# Kapitel 4 — Design & Implementierung: Notizen

Dieses Dokument enthaelt die strukturierten Notizen fuer Kapitel 4 der Bachelorarbeit.
Alle Abschnitte orientieren sich an Holzweissigs Anforderungen.

---

## 1. Artefakt-Steckbrief

| Feld | Inhalt |
|------|--------|
| **Name** | Counterfactual-Probing-System (CPS) |
| **Typ** | Lauffaehiges Software-Artefakt mit zwei Betriebsmodi |
| **Zweck** | Explikation impliziter Stakeholder-Annahmen durch CF-Fragen |
| **Modus 1** | Interaktives Chat-Interface (Streamlit) fuer echte Stakeholder |
| **Modus 2** | Automatisierter Batch-Modus mit Simulated Expert fuer Evaluation |
| **Input (M1)** | Texteingabe eines menschlichen Nutzers |
| **Input (M2)** | Datensatz-Eintrag + Simulated-Expert-Antworten |
| **Output** | Genau eine CF-Frage ODER Standard-Follow-up (Fallback) |

### Einsatzkontext (Doppelrolle)

1. **Standalone-Evaluation:** Batch-Modus gegen LLMREI-Baseline — wissenschaftlicher Kern.
2. **Praxiseinsatz:** Chat-Interface fuer echte Interviews, integrierbar ins Multi-Agent-System (IBM).

---

## 2. Anforderungen

### Funktionale Anforderungen (AF)

| ID | Anforderung | Quelle |
|----|-------------|--------|
| AF1 | CF-Frage nach jeder Stakeholder-Aussage generieren | Chang (2023) |
| AF2 | Bisherigen Konversationskontext beruecksichtigen | Korn et al. (2025) |
| AF3 | Keine redundanten Fragen (Tracking) | Ferrari-Guidelines |
| AF4 | Dialogische Formulierung, keine formelhaften Muster | Ho et al. (2023) |
| AF5 | Lauffaehiges Chat-Interface | DSR Relevance Cycle |
| AF6 | Simulated Expert Agent (Annahmen nur bei CF-Fragen) | Korn et al. (2025), MT-Bench |
| AF7 | Batch-Evaluationsmodus mit JSON-Logging | Reproduzierbarkeit |

### Nicht-funktionale Anforderungen (NF)

| ID | Anforderung | Quelle |
|----|-------------|--------|
| NF1 | Reproduzierbarkeit: Seeds, Temperatur, Modellversion | LLM-Eval-Praxis |
| NF2 | Praktikable Laufzeit pro Turn | Einsetzbarkeit |
| NF3 | Konsistentes, maschinenlesbares Ausgabeformat (JSON) | Replikation |
| NF4 | Robustheit bei ungeeigneten CF (Fallback-Logik) | Eigene Designentscheidung |

---

## 3. Architektur — Drei Schichten

### Schicht 1: Interface-Schicht
- **Modus 1:** Streamlit Chat-UI (`app.py`) — startbereit, kein Login
- **Modus 2:** Batch-Runner (`run_evaluation.py`) — vollautomatisch

### Schicht 2: Agenten-Schicht
- **Interview-Agent** (`src/agents/interview_agent.py`) — orchestriert Dialog, ruft CPM auf
- **Simulated Expert** (`src/agents/simulated_expert.py`) — nur Modus 2, LLM mit Profil

### Schicht 3: CPM-Kernmodul
1. **Context Memory Manager** (`src/core/context_memory.py`) — Konversationshistorie, gestellte Fragen
2. **Counterfactual Generator** (`src/core/counterfactual_generator.py`) — Annahmen-Detektion + CF-Frage in einem Schritt
3. **Question Quality Filter** (`src/core/quality_filter.py`) — Relevanz, Redundanz, Natuerlichkeit; PASS/FAIL

### Warum drei Komponenten?
Der Quality Filter ist keine optionale Optimierung — er gewaehrleistet Robustheit (NF4).
Ohne ihn waere das System abhaengig davon, dass jede generierte Frage sinnvoll ist.
Der Fallback auf Standard-Follow-ups sichert den Gespraechsfluss.

### DSR-Einbettung

| DSR-Zyklus | Inhalt |
|------------|--------|
| **Relevance** | ~30% Recall-Gap in LLMREI. Chat-UI zeigt Praxisbezug. |
| **Rigor** | Chang (2023), Korn et al. (2025), MT-Bench fuer Simulated Experts |
| **Design** | Build: CPS mit beiden Modi. Evaluate: n=100 gegen LLMREI-Baseline |

---

## 4. Designentscheidungen

### DE1: Zwei Modi statt reines Evaluationstool
- **Entschieden:** Chat-Interface + Batch-Modus
- **Alternative:** Nur Batch-Modus
- **Begruendung:** DSR Relevance Cycle verlangt Praxisbezug. Lauffaehiges Interface schliesst den Kreis.

### DE2: Simulated Expert statt echter Stakeholder
- **Entschieden:** LLM-basierter Simulated Expert
- **Alternative:** Echte Stakeholder-Interviews
- **Begruendung:** Reproduzierbarkeit, Ground-Truth-Kontrolle, Skalierbarkeit (n=100). Etabliert durch MT-Bench.

### DE3: Nur Counterfactual, keine anderen sokratischen Techniken
- **Entschieden:** Ausschliesslich Counterfactual Probing
- **Alternativen:** Definition, Elenchus, Maieutik, Dialektik
- **Begruendung:** Holzweissig-Prinzip „Tiefe vor Breite". Eine Technik tief > fuenf oberflaeachlich.

### DE4: Assumption-Detektion und Fragen-Generierung in einem Schritt
- **Entschieden:** Single-Prompt im CF-Generator
- **Alternative:** Zwei separate Komponenten (Detector + Generator)
- **Begruendung:** GPT-4o fuehrt beides in einem Schritt zuverlaessig aus. Zwei Schritte erhoehen Latenz ohne Qualitaetsgewinn.

### DE5: Fallback auf Standard-Follow-up statt Frage-Ablehnung
- **Entschieden:** Bei Filter-Fail: Standard-Follow-up
- **Alternativen:** Keine Frage / Fehlermeldung / erneuter Versuch
- **Begruendung:** Kohaerenter Gespraechsfluss. Standard-Follow-up = fairer Vergleichspunkt zur LLMREI-Baseline.

---

## 5. Evaluation-Ankuepfung (zu Kapitel 5)

### Metriken

| Anforderung | Metrik |
|-------------|--------|
| AF1 | Assumption Recall |
| AF2 | Turns-to-Assumption |
| AF3 | Redundanz-Rate |
| AF4 | Qualitative Error Analysis |
| AF6 | Ground-Truth-Abdeckung pro Szenario |
| NF4 | Fallback-Rate (Kontrollmetrik) |

### Versuchsaufbau

| Parameter | Wert |
|-----------|------|
| Baseline | LLMREI (Least-to-Most, Standard-Follow-ups) |
| Treatment | CPS (Batch-Modus) |
| Szenarien | 10 (5 LLMREI + 5 synthetisch) |
| Runs/Condition | 5 Seeds |
| **Total** | **n = 100 simulierte Interviews** |
| Statistik | Wilcoxon Signed-Rank, Cohen's d, 95%-KI |

---

## 6. Konfiguration und Reproduzierbarkeit

| Parameter | CPM | Simulated Expert | Baseline |
|-----------|-----|-------------------|----------|
| Modell | gpt-4o-2024-11-20 | gpt-4o-2024-11-20 | gpt-4o-2024-11-20 |
| Temperatur | 0.3 | 0.7 | 0.3 |
| Top-p | 1.0 | 1.0 | 1.0 |
| Max Tokens | 150 | 300 | 150 |
| Seed | fest, pro Run | fest, pro Run | fest, pro Run |
| Logging | JSON pro Turn | JSON pro Turn | JSON pro Turn |

---

## 7. Durchgaengige Pflichtpunkte (Holzweissig)

- [ ] Nur ein enges Problem behandeln
- [ ] Nur ein Artefakt (CPS mit beiden Modi = ein Artefakt)
- [ ] Keine reine Projektdokumentation — jede Entscheidung wissenschaftlich begruenden
- [ ] Jede wesentliche Aussage mit Quelle belegen
- [ ] Architekturdiagramme, Sequenzdiagramme, Prompt-Templates in den Text
- [ ] Reproduzierbarkeit vollstaendig dokumentieren
- [ ] Chat-Interface muss lauffaehig und startbereit sein
- [ ] Batch-Modus muss vollautomatisch laufen
