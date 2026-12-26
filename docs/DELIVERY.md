# DreamLedger AI V2 delivery

Branch dreamledger-v2. No deletions, staging, commits, pushes or retraining. Git status includes work already in progress at handoff. The calculator and schemas contain both existing and new changes.

## Verification

Python 3.14.2, scikit-learn 1.8.0. The final pytest run passed 97 tests in 9.42 seconds with one Starlette warning about the deprecated AnyIO BlockingPortal alias. The Chrome test used an isolated temporary database and real loopback Uvicorn server. The regular server also returned HTTP 200 at / and ok at /health. JavaScript syntax, pip check and Compose configuration passed. The Docker engine was unavailable. Hosted CI and live Groq were not exercised. Groq success and failures were mocked. PDF uses standard Helvetica with limited Unicode coverage.

## Final review

The final review added docs/DEPLOYMENT.md and linked it from README.md. Both the README and models/MODEL_CARD.md now use UTF-8. src/financial_calculator.py rounds required SIPs upward to a payable paisa, with regression tests in tests/test_v2.py. main.py sets no-store for API responses and adds browser privacy headers. Dockerfile accepts the hosting port. tests/test_browser.py supports the Chromium channel selected in .github/workflows/ci.yml, which now installs the browser and checks the packaged container.

The inventory and Git status below are the original V2 handoff snapshot, before the user staged the files and the final review edits were made.

## Working tree by file

M means modified. ?? means new and untracked. No removed files.

| Git | Path | Purpose |
|---|---|---|
| M | `.env.example` | Blank optional Groq configuration and SQLite path |
| M | `.gitignore` | Exclude private environment variants, databases, generated reports and caches |
| M | `README.md` | Document setup, measured metrics, assumptions, privacy and verification |
| M | `data/salary_data.csv` | Existing cleaned 6,620-row dataset preserved |
| M | `frontend/index.html` | Replace the inline page with responsive dashboard sections and forms |
| M | `main.py` | Serve dashboard, metadata, calculations, reports, authentication, saved plans and local Q&A |
| M | `models/MODEL_CARD.md` | Replace obsolete model description with grouped evaluation and uncertainty |
| M | `models/model_comparison.json` | Existing measured V2 metrics preserved |
| M | `models/salary_model.pkl` | Existing trained Gradient Boosting bundle preserved |
| M | `requirements.txt` | Align runtime and test dependencies with the tested environment and add ReportLab |
| M | `run_demo.py` | Use the bundled model without automatic retraining |
| M | `scripts/evaluate_model.py` | Isolate the V1 benchmark reader and outputs from V2 files |
| M | `src/advisor.py` | Minimize optional Groq payload and handle failures without returning debug details |
| M | `src/financial_calculator.py` | Keep V2 calculations, stabilize small-rate arithmetic and restore the legacy car split |
| M | `src/groq_agent.py` | Keep natural-language demo local and remove duplicate provider calls |
| M | `src/planner.py` | Integrate actual and estimated income, goal balances, proportional paise allocation and projections |
| M | `src/rag/knowledge_base/about_this_project.txt` | Describe current model features, uncertainty and local retrieval |
| M | `src/rag/knowledge_base/goal_planning_rules.txt` | Document inflation, EMI, funding gaps and allocation |
| M | `src/rag/knowledge_base/knowledge_base.txt` | Replace obsolete capacity rules with budgeting and scenario guidance |
| M | `src/rag/knowledge_base/salary_and_take_home_basics.txt` | Distinguish take-home pay from advertised earnings |
| M | `src/rag/rag_engine.py` | Expand common acronym queries and pair each excerpt with a filename |
| M | `src/salary_predictor.py` | Existing V2 model loader, options and prediction intervals preserved |
| M | `src/schemas.py` | Retain V2 request and response fields and require at least one paisa per custom target |
| M | `src/train_model.py` | Existing grouped training and preprocessing pipeline preserved |
| M | `tests/test_advisor.py` | Check provider error redaction |
| M | `tests/test_api.py` | Verify HTML root and schema rejection of missing goals |
| M | `tests/test_cases.py` | Check unsupported role handling |
| M | `tests/test_financial_calculator.py` | Align validation messages with current calculator |
| M | `tests/test_salary_predictor.py` | Test supported inputs, rejection and prediction intervals |
| M | `tests/test_schemas.py` | Construct complete V2 response fixtures |
| M | `tests/test_train_model.py` | Validate actual preprocessing using a temporary CSV without training |
| ?? | `.dockerignore` | Limit image context to runtime assets |
| ?? | `.github/workflows/ci.yml` | Run Python and Chrome tests plus JS syntax validation on pushes and pull requests |
| ?? | `Dockerfile` | Package FastAPI with a non-root runtime account |
| ?? | `compose.yaml` | Bind locally and persist SQLite in a volume |
| ?? | `data/DATASET_CARD.md` | Record source, license, transformations and sampling limitations |
| ?? | `data/legacy/model_comparison.json` | Existing historical model comparison preserved |
| ?? | `data/legacy/salary_data.csv` | Existing earlier salary benchmark preserved |
| ?? | `data/source/LICENSE.txt` | Original Fliar BI license preserved |
| ?? | `data/source/india_salary_benchmarks_2026_sample.csv` | Existing raw sample preserved and checksum verified |
| ?? | `docs/DELIVERY.md` | Record every working-tree change and final file inventory |
| ?? | `docs/UPGRADE_GUIDE.md` | Document configuration, API contracts, migration and model maintenance |
| ?? | `frontend/app.js` | Connect dashboard, interactive charts, demo, sessions, tools and report downloads |
| ?? | `frontend/styles.css` | Implement responsive navy and emerald layout, focus areas and light/dark themes |
| ?? | `src/report_generator.py` | Render paginated financial profile, SIP requirements, outcomes and limitations |
| ?? | `src/scenario_simulator.py` | Calculate before/after plans and monthly differences |
| ?? | `src/storage.py` | Store users, password verifiers, session digests and owner-scoped plans |
| ?? | `tests/test_browser.py` | Verify the live Uvicorn dashboard in desktop and mobile-width Chrome |
| ?? | `tests/test_v2.py` | Exercise allocation, EMI, PDF, consent, RAG, account isolation, expiration and validation |

## Final project structure

All tracked and nonignored new files, excluding the private environment, caches and runtime data.

```text
financial_planner/
  .dockerignore
  .env.example
  .github/workflows/ci.yml
  .gitignore
  Dockerfile
  README.md
  compose.yaml
  data/DATASET_CARD.md
  data/city_goal_costs.csv
  data/legacy/model_comparison.json
  data/legacy/salary_data.csv
  data/salary_data.csv
  data/source/LICENSE.txt
  data/source/india_salary_benchmarks_2026_sample.csv
  docs/DELIVERY.md
  docs/UPGRADE_GUIDE.md
  frontend/app.js
  frontend/index.html
  frontend/styles.css
  main.py
  models/MODEL_CARD.md
  models/metrics.json
  models/model_comparison.json
  models/salary_model.pkl
  requirements.txt
  run_demo.py
  scripts/evaluate_model.py
  src/__init__.py
  src/advisor.py
  src/agent_tools.py
  src/financial_calculator.py
  src/goal_cost_lookup.py
  src/groq_agent.py
  src/planner.py
  src/rag/__init__.py
  src/rag/knowledge_base/about_this_project.txt
  src/rag/knowledge_base/city_and_cost_of_living.txt
  src/rag/knowledge_base/financial_glossary.txt
  src/rag/knowledge_base/financial_guidelines.txt
  src/rag/knowledge_base/goal_planning_rules.txt
  src/rag/knowledge_base/goal_specific_planning.txt
  src/rag/knowledge_base/investment_categories.txt
  src/rag/knowledge_base/knowledge_base.txt
  src/rag/knowledge_base/salary_and_take_home_basics.txt
  src/rag/knowledge_base/sip_and_mutual_funds.txt
  src/rag/rag_engine.py
  src/report_generator.py
  src/salary_predictor.py
  src/scenario_simulator.py
  src/schemas.py
  src/storage.py
  src/train_model.py
  tests/test_advisor.py
  tests/test_agent_tools.py
  tests/test_api.py
  tests/test_browser.py
  tests/test_cases.py
  tests/test_financial_calculator.py
  tests/test_goal_cost_lookup.py
  tests/test_rag_engine.py
  tests/test_results.md
  tests/test_salary_predictor.py
  tests/test_schemas.py
  tests/test_train_model.py
  tests/test_v2.py
```

## Git status at delivery

```text
 M .env.example
 M .gitignore
 M README.md
 M data/salary_data.csv
 M frontend/index.html
 M main.py
 M models/MODEL_CARD.md
 M models/model_comparison.json
 M models/salary_model.pkl
 M requirements.txt
 M run_demo.py
 M scripts/evaluate_model.py
 M src/advisor.py
 M src/financial_calculator.py
 M src/groq_agent.py
 M src/planner.py
 M src/rag/knowledge_base/about_this_project.txt
 M src/rag/knowledge_base/goal_planning_rules.txt
 M src/rag/knowledge_base/knowledge_base.txt
 M src/rag/knowledge_base/salary_and_take_home_basics.txt
 M src/rag/rag_engine.py
 M src/salary_predictor.py
 M src/schemas.py
 M src/train_model.py
 M tests/test_advisor.py
 M tests/test_api.py
 M tests/test_cases.py
 M tests/test_financial_calculator.py
 M tests/test_salary_predictor.py
 M tests/test_schemas.py
 M tests/test_train_model.py
?? .dockerignore
?? .github/workflows/ci.yml
?? Dockerfile
?? compose.yaml
?? data/DATASET_CARD.md
?? data/legacy/model_comparison.json
?? data/legacy/salary_data.csv
?? data/source/LICENSE.txt
?? data/source/india_salary_benchmarks_2026_sample.csv
?? docs/DELIVERY.md
?? docs/UPGRADE_GUIDE.md
?? frontend/app.js
?? frontend/styles.css
?? src/report_generator.py
?? src/scenario_simulator.py
?? src/storage.py
?? tests/test_browser.py
?? tests/test_v2.py
```
