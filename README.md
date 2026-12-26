# DreamLedger AI V2

A local FastAPI dashboard for planning goals in Indian rupees. Choose **Try Demo** for labelled sample data or **Plan builder** for a fresh plan. Use **Start fresh** to discard the demo. No account or Groq key is required for calculations.

## Run on Windows

```powershell
Set-Location D:\WebSk_Project\financial_planner
.\myenv\Scripts\python.exe -m pip install -r requirements.txt
.\myenv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open [the dashboard](http://127.0.0.1:8000/) or [the interactive API](http://127.0.0.1:8000/docs). For a new environment, run `py -3.14 -m venv myenv` first. Alternatively use `docker compose up --build`. Compose keeps SQLite in the plans volume.

## Planning conventions

Enter monthly take-home pay or use estimated advertised pay times an editable take-home percentage. Exclude EMI from expenses. Capacity is the lower of the income savings target and disposable cash, floored at zero. Assign each existing balance to one goal only. Blank preset costs use illustrative city averages. Car and home presets use full prices.

Costs compound annually. Existing balances compound monthly and SIPs start each month. Enter annual rates as percentages in the UI or fractions in JSON. Annual return divided by 12 gives the monthly rate. At zero return the remaining amount is spread evenly. Required SIPs round up to the next paisa when necessary to cover the target. Limited capacity is distributed proportionally by largest remainder. Positive required SIP minus capacity means shortfall. Unused capacity stays unallocated.

Progress measures projected funding at the deadline. The chart freezes each completed balance and stops its SIP. It shows cumulative goal funding, not liquid net worth. Assumptions exclude taxes, fees, withdrawals and income changes. Returns and costs can vary. This is an educational simulator.

## Salary model

Fliar Research India Salary Data 2026 sample, copyright 2026 Fliar BI, [CC BY-NC 4.0](data/source/LICENSE.txt). The pipeline retained 6,620 of 12,958 records. Gradient Boosting had the lowest five-fold employer-grouped MAE of INR 49,474.52. Held-out monthly MAE was INR 43,408.86, median absolute error INR 17,755.16 and R² 0.1652. Advertised salary estimates have significant uncertainty. Prefer actual pay. See the [dataset](data/DATASET_CARD.md), [model card](models/MODEL_CARD.md) and [stored results](models/model_comparison.json).

## Privacy and testing

Credentials use salted PBKDF2-HMAC-SHA256 with 600,000 iterations. Random bearer tokens expire after 24 hours. SQLite stores token digests and unencrypted plan inputs. The browser holds the token in memory until sign-out or refresh. Protect database files and backups. Use local loopback. Add HTTPS, request throttling and operational monitoring before wider deployment.

Local search returns matching excerpts with filenames or declines unsupported questions. Retrieval can be irrelevant. Groq is optional and may make mistakes. Only the selected plan summary goes to Groq after opt-in. See [upgrade and API details](docs/UPGRADE_GUIDE.md).

```powershell
.\myenv\Scripts\python.exe -m pip install playwright
.\myenv\Scripts\python.exe -m pytest tests -q
```

The browser test uses installed Google Chrome and an isolated SQLite file. It skips if Playwright is absent. Tests and demo reuse the supplied model. Only load trusted joblib artifacts.

## Publish and deploy

See the [GitHub and hosting guide](docs/DEPLOYMENT.md) for branch publishing, CI, persistent SQLite storage and deployment checks.
