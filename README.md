# Smart Task Analyzer

## What is this
A mini-application that scores and prioritizes tasks. Backend is Django (no DRF required). Frontend is vanilla HTML/CSS/JS that talks to the API endpoints.

## How priority scoring works (short)
- **Urgency**: based on due date. Overdue tasks get a strong boost. Near-due (1-3 days) also score high.
- **Importance**: user-rated 1-10 mapped to 0-1.
- **Effort**: lower estimated hours are treated as "quick wins". <=1h maps high.
- **Dependencies**: tasks that block other tasks get bonus points.
These are combined with weights (configurable) to compute a final score 0-100.

## Project Structure
See folders `backend/` and `frontend/` in this repo.

## Setup (run locally)
1. Create and activate a virtualenv:
   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```
2. Install requirements:
   ```bash
   pip install -r backend/requirements.txt
   ```
3. Run migrations & start server:
   ```bash
   cd backend
   python manage.py migrate
   python manage.py runserver
   ```
4. Open `frontend/index.html` in your browser (or serve it from a static server). The frontend expects API at `http://127.0.0.1:8000/api/tasks/...`

## Running tests
```bash
cd backend
python -m unittest tasks.tests
```

## How to publish to GitHub (quick guide)
1. Initialize a git repo in project root:
   ```bash
   git init
   git add .
   git commit -m "Initial commit - Smart Task Analyzer"
   ```
2. Create a new repository on GitHub (via web UI) and copy the remote URL (e.g., `git@github.com:USERNAME/repo.git`).
3. Add remote and push:
   ```bash
   git remote add origin <REMOTE_URL>
   git branch -M main
   git push -u origin main
   ```

## Design decisions & trade-offs (short)
- Kept implementation framework-light (no DRF) to reduce dependencies.
- Algorithm favors overdue tasks and balances importance vs effort.
- Circular dependencies are detected and returned as a 400 error.
- Configurable weights can be passed (not exposed via UI in this version).

## Future improvements
- Add persistent Task model CRUD and admin UI.
- Add weight controls in frontend.
- Visualize dependencies and detect cycles in UI.
