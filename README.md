# AI Consolidation Workbench - front-end prototype

This is a **UI-only** Streamlit demonstration. It does **not** perform actual consolidation or call an AI model. The P&L figures are fictional and illustrative.

## Deploy in browser
1. Create a GitHub repository approved by your organization.
2. Upload `app.py` and `requirements.txt` from this package to the repository root.
3. Visit https://share.streamlit.io and choose **Deploy a public app from GitHub**.
4. Select the repository and choose `app.py` as the main file, then deploy.
5. Open the generated URL and use the sidebar to navigate.

Use **synthetic data only**. Confirm that your organization permits GitHub and Streamlit Community Cloud before uploading files. Never upload client financial data or proprietary prompts to a public demonstration environment.

## Next engineering milestone
Add validated input schema, persisted rule configuration, deterministic FX/IC/adjustment calculations, hierarchy roll-up, reconciliation tests, and only then an approved server-side AI connection.
