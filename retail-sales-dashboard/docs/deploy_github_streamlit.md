# Host this project on GitHub and Streamlit (step by step)

You need: a free **GitHub** account (github.com) and the project folder unzipped on your computer.
Time: about 20 minutes. No coding needed.

---

## Part A: Put the project on GitHub

### Option 1: Upload in the browser (easiest)
1. Go to **github.com** and sign in.
2. Click **+** (top right) > **New repository**.
3. Repository name: `retail-sales-dashboard`.
   Description: `Retail sales analysis: SQL data prep + Power BI + Tableau + Streamlit`.
4. Choose **Public** (recruiters must be able to see it).
5. Leave "Add a README" **unticked** (the project already has one). Click **Create repository**.
6. On the empty repo page click the link **uploading an existing file**.
7. Open the unzipped `retail-sales-dashboard` folder on your computer, select **everything inside it**
   (`app.py`, `requirements.txt`, `README.md`, and the folders `data`, `sql`, `scripts`, `docs`, `powerbi`, `images`, `.streamlit`)
   and drag it all onto the upload area. Folders keep their structure.
   - Files starting with a dot (`.streamlit`, `.gitignore`) are hidden by default.
     Windows: File Explorer > **View > Show > Hidden items**. Mac: press **Cmd + Shift + .** in Finder.
     If `.streamlit` doesn't upload, it's fine: it only sets the colour theme.
8. Commit message: `Initial commit`. Click **Commit changes**.
9. Check the repo page: `app.py` and `requirements.txt` must be at the **top level**, not inside another folder.

### Option 2: Git command line (if you have Git installed)
```bash
cd path/to/retail-sales-dashboard
git init
git add .
git commit -m "Initial commit: SQL pipeline, dashboards, Streamlit app"
git branch -M main
git remote add origin https://github.com/<your-username>/retail-sales-dashboard.git
git push -u origin main
```
GitHub will ask you to log in the first time (use the browser pop-up, or a Personal Access Token as the password).

---

## Part B: Deploy the dashboard on Streamlit Community Cloud (free)
1. Go to **share.streamlit.io** and click **Continue with GitHub**. Approve the permissions.
2. Click **Create app** (top right).
3. When asked "Do you already have an app?", click **Yup, I have an app**.
4. Fill in:
   - **Repository**: `<your-username>/retail-sales-dashboard`
   - **Branch**: `main`
   - **Main file path**: `app.py`
   - **App URL** (optional): pick something short, e.g. `anish-retail-sales` → `https://anish-retail-sales.streamlit.app`
5. Click **Advanced settings** > Python version **3.12** > **Save**.
6. Click **Deploy**. It installs the packages in `requirements.txt` and starts the app in a few minutes.
7. The dashboard opens at your `*.streamlit.app` link. Test the filters and tabs.

**If it fails**, click **Manage app** (bottom right) to see the logs. Common causes:
- `ModuleNotFoundError` → `requirements.txt` is missing or not at the top level of the repo.
- `FileNotFoundError ... sales_flat_for_tableau.csv` → the `data/prepared/` folder wasn't uploaded.

Free apps go to sleep after a while without visitors. Anyone opening the link clicks
"Yes, get this app back up" and it wakes in about 30 seconds. That's normal.

---

## Part C: Make the repo look finished
1. **Add the live link to the README**: on GitHub open `README.md` > pencil icon, replace
   `<your-app>` in the "Live demo" line with your real link, then **Commit changes**.
2. **About box** (gear icon on the repo's right side): paste the Streamlit link into **Website**,
   add topics: `sql`, `power-bi`, `tableau`, `streamlit`, `data-analysis`, `dashboard`.
3. When the Power BI and Tableau dashboards are built, upload the `.pbix` into `powerbi/`,
   screenshots into `images/`, and add the Tableau Public link to the README.
4. **Pin the repo** on your GitHub profile: profile page > **Customize your pins**.
5. On your resume, link both: `GitHub: github.com/<you>/retail-sales-dashboard` and `Live demo: <app>.streamlit.app`.

Every time you change a file on GitHub, the Streamlit app updates automatically within a minute.

## Run it on your own computer (optional)
```bash
pip install -r requirements.txt
streamlit run app.py
```
It opens at http://localhost:8501.
