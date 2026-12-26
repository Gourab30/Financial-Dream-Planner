# Upgrading to DreamLedger AI V2

Keep the existing Python 3.14 environment, source license and trusted model bundle. Follow the [run commands](../README.md). Back up any SQLite database with the service stopped. The first account operation creates the schema. Set DREAM_DB to a writable file for a different location. Docker uses /state/plans.sqlite3. The previous frontend file URL is replaced by the HTTP root.

Keep .env private. For optional commentary only, add GROQ_API_KEY and optionally GROQ_MODEL using .env.example as a guide. The UI resets consent after each request. The API sends budget income, expenses, EMI, capacity, required SIP and gap only when allow_groq=true. Missing credentials or provider failures yield a local explanation. The CLI and local search stay offline.

## API map

- GET /health, /cities, /options and /model/performance expose readiness, choices and recorded evaluation.
- POST /plan, /plan/advice and /report take the same input. For example `{"city":"Pune","actual_monthly_income":60000,"home_years":12,"monthly_expenses":25000}`. Omit income for ML. Use supported roles and bands from /options. Missing goals return 422.
- POST /scenario takes baseline and proposed plan objects. Deltas equal proposed minus baseline.
- POST /emi takes principal, annual_rate as a fraction and months. POST /rag/query takes query.
- POST /auth/register then /auth/login with username and password of 12 to 256 characters. Send the token as an Authorization Bearer header. POST /auth/logout revokes that session.
- GET or POST /plans lists or saves inputs. GET or DELETE /plans/{id} reads or deletes one. Reopening recalculates with the current model. DELETE /account removes all owned plans and sessions.

## Model maintenance

Normal startup and run_demo.py never train. Only an intentional `python -m src.train_model` overwrites the cleaned CSV, model and comparison. The old scripts/evaluate_model.py targets data/legacy only. models/metrics.json and tests/test_results.md are historical. Use pytest for current results.
