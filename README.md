# AI Consolidation Workbench v0.2 (front-end)

Changes: Management is the only selectable consolidation type/framework. Accounting, IFRS and IFRS + management adjustments are visibly unavailable. Scenario is Actual + Plan only. Upload Data first asks for Actual and Plan month counts, which must sum to 12, then accepts a single combined Excel/CSV file with `Period`, `Scenario`, `Entity`, `Account`, `Currency`, `Amount` columns. Period uses `YYYY-MM`, with Actual months starting in January and Plan covering the remaining months. Basic row checks are included. Mapping, hierarchy and FX files remain separate.

## Update your deployed Streamlit app
1. Extract this ZIP.
2. In GitHub, replace `app.py` and `requirements.txt` in the repository root.
3. Commit changes and refresh Streamlit after it redeploys.

**UI prototype only:** Uploaded files are previewed and checked, not consolidated. P&L figures are fictional. AI is not connected. Use synthetic data only.
