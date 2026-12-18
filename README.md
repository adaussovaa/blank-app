# AI Consolidation Workbench v0.3
Upload Data now has an **Upload and confirm data** button. Select all four files, choose the 9 Actual + 3 Plan month split, and click the button. After basic validation, all four dataframes are kept in Streamlit session state for the Rules and P&L pages. Rules displays the uploaded tables. P&L shows imported source balances by account, scenario and currency, but **does not calculate consolidated results**. The older illustrative P&L remains explicitly marked illustrative.

## Deployment
Replace `app.py` and `requirements.txt` in your GitHub repository and commit. Keep only `requirements.txt` as the dependency configuration, as discussed earlier. Refresh your Streamlit app.

This is session-only storage, not a database. Data may disappear after restart or session expiry. Use synthetic data only.
