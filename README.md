# International Orders Dashboard

A Streamlit dashboard for exploring synthetic shop sales by category and country. The sample raw data deliberately includes inconsistent formatting and invalid rows so the cleaning pipeline can demonstrate validation and reporting.

## Run locally

```powershell
python -m pip install -r requirements.txt
python pipeline.py
python -m streamlit run streamlit.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## Publish with GitHub and Streamlit Community Cloud

GitHub Pages only hosts static sites; this Python/Streamlit dashboard should be hosted by Streamlit Community Cloud and connected to its GitHub repository.

1. Create a **public** repository on GitHub. Do not add a README or other starter files if you plan to push this existing project.
2. Ensure Git has an author identity configured. Set these once if needed, replacing the example values:

   ```powershell
   git config --global user.name "Your Name"
   git config --global user.email "your-github-email@example.com"
   ```

   You can use the GitHub-provided `noreply` email from your account settings instead of a personal email.
3. From this project folder, commit and push the project to the new repository:

   ```powershell
   git add .
   git status
   git commit -m "Prepare shop dashboard"
   git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
   git push -u origin main
   ```

4. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub, create a new app, select the repository and `main` branch, and set the app file to `streamlit.py`.
5. Deploy. Streamlit Community Cloud will install dependencies from `requirements.txt`; share the generated app URL to make the dashboard available worldwide.

The included GitHub Actions workflow compiles the Python files, runs the data pipeline, and smoke-tests the Streamlit app on pushes and pull requests. The synthetic CSV data and generated clean dashboard CSVs are included in the repository; the SQLite database is ignored and recreated by the pipeline.
