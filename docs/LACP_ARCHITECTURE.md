# L-A-C-P — LLM-Agentic-Control-Plane

> **Lead. Audit. Control. Prove.**
> Architecture de contrôle déterministe pour agents IA de développement et de livraison logicielle.

---

## Vision & Problème Résolu

En production, les agents IA échouent rarement par manque de capacité générative ; ils échouent par **absence de contrôle système** : perte d'état entre sessions, dérive cognitive (complaisance, affirmations non prouvées), amnésie architecturale, communication inter-agents non vérifiée, et absence de vérifications déterministes avant livraison.

**L-A-C-P (`LLM-Agentic-Control-Plane`)** résout ces 5 défaillances structurelles en fournissant un plan de contrôle modulaire composé de **5 sous-systèmes** vérifiables.

```mermaid
flowchart TB
    K["1. Noyau d'Orchestration (Kernel)<br/>TASKS.md + rsi_orchestrator.py"] --> R["3. Régulation Cognitive (Runtime Guard)<br/>cognitive-persona-arbiter + response-integrity-auditor"]
    K --> M["4. Mémoire Persistante (Memory Subsystem)<br/>memory_journal.py + memory_engine.py + cognitive-heartbeat"]
    R --> B["2. Bus IPC Inter-Agents (AHC-1)<br/>handoff_bus.py (JSON immuable + sha256 + threads)"]
    B --> V["5. Verifiers Déterministes (Syscalls)<br/>ship-integrity-gate | modern-web-audit-gate | repo-readiness | ai-safety-auditor | ai-gouvernance-auditor"]
    V --> K
```

---

## Les 5 Piliers de L-A-C-P

### 1. Noyau d'Orchestration (*Kernel*)
- **Problème résolu :** Les agents improvisent hors périmètre, modifient des fichiers non suivis, ignorent les échecs partiels et saturent les logs ou le contexte.
- **Mécanisme dans L-A-C-P :**
  - **Source de vérité unique (`docs/TASKS.md`) :** toute modification est rattachée à une tâche (`TASK-DOMAIN-XX`) bornée (`< 250` lignes, archivage via `--rollover`).
  - **Orchestrateur (`evals/rsi_orchestrator.py`) :** suivi d'état strict (`[-]` en cours, `[!]` bloqué, `[x]` validé), cadence d'évaluation progressive (`--quick` puis suite complète) et **blocage dur** en cas d'échec ou de dérive de scope (`--guardrail`).
- **Objectif :** Garantir qu'aucun travail n'avance sans contrat de tâche, critère d'acceptation ni preuve d'exécution.

---

### 2. Bus IPC Inter-Agents (*Message Bus — AHC-1*)
- **Problème résolu :** Quand plusieurs agents ou skills collaborent, les échanges en texte libre perdent des faits critiques, mélangent les contextes et empêchent toute traçabilité.
- **Mécanisme dans L-A-C-P :**
  - **Protocole `AHC-1` (`evals/handoff_bus.py`) :** échanges via manifestes JSON immuables sous `docs/handoffs/HO-YYYYMMDD-NNNN.json`.
  - **Intégrité & Filiation :** empreinte `sha256` sur les artefacts confinés au workspace, liaisons par `thread_id` / `reply_to` (aucune réécriture en place), vérification de `task_id` et blocage des fuites de secrets.
- **Objectif :** Permettre à un skill (ex. `ai-safety-auditor`) de transmettre des constats prouvés à un autre (ex. `ai-gouvernance-auditor`) sans perte ni altération.

---

### 3. Régulation Cognitive (*Runtime Guard*)
- **Problème résolu :** Les LLM souffrent de biais natifs : complaisance (*sycophancy*), lissage de confiance, affirmations inventées (*hallucinations*), et confusion entre supposition et fait observé.
- **Mécanisme dans L-A-C-P :**
  - **`cognitive-persona-arbiter` :** routage déterministe (`deterministic > analytical > conversational`), vérification des prémisses avant exécution et calibration épistémique.
  - **`response-integrity-auditor` :** séparation stricte `[VERIFIED]` vs `[HYPOTHESIS]`, preuve par outil avant jugement, échelle de sévérité unifiée (`P0`/`P1`/`P2`) et contrôle pré-action avant toute opération irréversible.
- **Objectif :** Neutraliser la dérive cognitive à chaque tour et empêcher toute affirmation technique non prouvée.

---

### 4. Mémoire Persistante (*Memory Subsystem*)
- **Problème résolu :** D'une session à l'autre, les agents oublient les décisions passées, répètent les mêmes erreurs ou saturent leur fenêtre de contexte avec des règles monolithiques.
- **Mécanisme dans L-A-C-P :**
  - **Mémoire décisionnelle append-only (`evals/memory_journal.py` → `docs/memory/`) :** journal immuable (`journal.jsonl`) des décisions, alternatives rejetées, constats et questions ouvertes, avec synthèse générée (`MEMORY.md`).
  - **Mémoire procédurale modulaire (`evals/memory_engine.py` + `cognitive-heartbeat`) :** règles atomiques `< 80` lignes sous `.agents/rules/modules/`, injectées dynamiquement à la demande selon les fichiers ciblés et convergées entre projets.
- **Objectif :** Capitaliser chaque correction (`FAIL -> PASS`) sans jamais dégrader ni saturer le contexte actif.

---

### 5. *Verifiers* Déterministes (*Syscalls*)
- **Problème résolu :** Demander à un LLM « est-ce que mon site, mon repo ou mon agent est sécurisé et prêt ? » produit des notes subjectives et non reproductibles.
- **Mécanisme dans L-A-C-P :** Des scripts Python zéro-dépendance qui mesurent l'état réel sur disque, en Git ou en runtime :
  - **`ship-integrity-gate` :** gate pré-commit/release (CVE OSV.dev, secrets, assets, N+1, LCP, RLS, Server Actions).
  - **`modern-web-audit-gate` :** audit web en 10 domaines / 60 contrôles, score `/100`, delta historique et backlog RSI.
  - **`repo-readiness` :** checklist de publication GitHub (12 points Launch, 5 Extra Credit non bloquants, 4 piliers Repo Health bloquants).
  - **`ai-safety-auditor` :** évaluation de sûreté IA (8 domaines / 38 contrôles) avec handoff vers la gouvernance.
  - **`ai-gouvernance-auditor` :** cartographie consultative multi-juridictions (EU/US/UK) et feuille de route de gouvernance.
- **Objectif :** Remplacer l'estimation subjective du LLM par des mesures reproductibles, auditables et bloquantes quand la sécurité ou la qualité l'exigent.

---

## Synthèse

| Couche L-A-C-P | Rôle Système | Composants Clés |
| :--- | :--- | :--- |
| **Kernel** | État, cadence & blocage | `docs/TASKS.md`, `evals/rsi_orchestrator.py` |
| **IPC Bus** | Contrats inter-agents immuables | `evals/handoff_bus.py` (`AHC-1`, `sha256`, threads) |
| **Runtime Guard** | Anti-dérive & preuve factuelle | `cognitive-persona-arbiter`, `response-integrity-auditor` |
| **Memory** | Décisions durables & règles ciblées | `evals/memory_journal.py`, `evals/memory_engine.py`, `cognitive-heartbeat` |
| **Syscalls / Verifiers** | Mesures déterministes & gates | `ship-integrity-gate`, `modern-web-audit-gate`, `repo-readiness`, `ai-safety-auditor`, `ai-gouvernance-auditor` |
