# Publish DreamLedger and host the live app

## GitHub repository

Run these commands in the repository after reviewing the staged V2 changes. They include the final review edits without staging unrelated local files.

```powershell
git status --short
git add -- .github/workflows/ci.yml Dockerfile README.md docs/DEPLOYMENT.md docs/DELIVERY.md models/MODEL_CARD.md main.py src/financial_calculator.py tests/test_browser.py tests/test_v2.py
git diff --cached --check
git diff --cached --stat
git commit -m "Complete DreamLedger AI V2 and verify planning and deployment"
git push -u origin dreamledger-v2
```

Keep .env, local databases and credentials out of Git. Preserve data/source/LICENSE.txt and the dataset attribution. The salary data is licensed for noncommercial use. On GitHub open a pull request from dreamledger-v2 into main. Check the Actions logs for the tests and container smoke check. Merge after they pass. Avoid force pushing. [GitHub push guide](https://docs.github.com/en/get-started/using-git/pushing-commits-to-a-remote-repository).

## Live application

[GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) provides static hosting. DreamLedger also needs Python, FastAPI, the trained model and writable storage. Serve the entire application together.

One option is a [Render web service](https://render.com/docs/deploy-fastapi) connected to the merged GitHub main branch. Choose the Python 3 runtime explicitly and leave the root directory at the repository root.

| Setting | Value |
| --- | --- |
| Build | `pip install -r requirements.txt` |
| Start | `python -m uvicorn main:app --host 0.0.0.0 --port $PORT` |
| Health check | `/health` |
| PYTHON_VERSION | `3.14.2` |
| DREAM_DB | `/var/data/dreamledger.sqlite3` |
| Persistent disk mount | `/var/data` |

Attach a [persistent disk](https://render.com/docs/disks) before starting the service. This requires a paid service. Use a single instance with SQLite. For a temporary demo without a disk, omit DREAM_DB, use sample data only and expect accounts and plans to disappear on restart or redeploy. Check the [Python version setting](https://render.com/docs/python-version) if provisioning fails.

Leave GROQ_API_KEY unset for a public demo. The opt-in endpoint would otherwise let visitors use the server's provider quota. Before collecting real financial data, restrict access, configure rate limits and protect the database and backups. Store secrets only in the hosting environment. Never put them in frontend JavaScript.

## Verify

Open the service URL with /health appended and expect `{"status":"ok"}`. Open the root page, use Try Demo, compare a scenario and download a PDF. For persistent deployments, save a sample plan with a test account, restart the service, sign in again and verify the plan is still present. Delete the test account afterwards.
