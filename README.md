# OptiLoad — Smart Load Optimization System

A full-stack web application that optimizes how cartons are packed into shipping containers, using a real 3D bin-packing algorithm. Built with Flask (Python), MySQL (SQLite for local dev), and vanilla HTML/CSS/JS.

> Academic / portfolio project — demonstrates full-stack development, database design, REST API design, and a genuine algorithmic problem (3D Container Loading Problem).

---

## What it does

1. Create a **container** profile (dimensions + max weight).
2. Add **carton** types (dimensions, weight, quantity) to that container's load job.
3. Run **optimization** — the app arranges cartons inside the container to maximize space utilization while respecting the weight limit.
4. View the result: utilization %, remaining space, efficiency score, and the exact (x, y, z) position of every placed carton.
5. Export the result as **PDF** or **Excel**.
6. Review past runs under **Reports**, and (for admins) see system-wide usage stats.

---

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript (vanilla, no framework) |
| Backend | Python 3 + Flask |
| Database | MySQL in production, SQLite for zero-config local development |
| Auth | Flask-Login + Werkzeug password hashing |
| Exports | ReportLab (PDF), openpyxl (Excel) |
| Charts | Chart.js |

---

## The algorithm

OptiLoad implements the **Extreme Point-Based First-Fit-Decreasing (EP-FFD)** heuristic for 3D bin packing:

1. Sort all cartons by volume, largest first.
2. Maintain a set of candidate "extreme points" — legal corner positions for the next carton, derived from boxes already placed.
3. For each carton, try every extreme point (floor-up, back-to-front, left-to-right) and every rotation (up to 6 orientations), placing it at the first position that fits, doesn't overlap another box, and keeps total weight under the container's limit.
4. Placing a box generates three new extreme points from its far corners.
5. Anything that can't be placed is reported as unplaced.

Full write-up: see `about.html` in the running app, or `backend/app/services/optimizer.py` (heavily commented).

**Complexity:** O(n³) worst case for n carton units — a few hundred cartons resolve in well under a second.

---

## Project structure

```
optiload/
├── backend/            Flask app (routes, models, services, tests)
├── frontend/            Static HTML/CSS/JS (served by Flask)
├── database/            MySQL schema.sql + seed_data.sql
├── docs/                 Diagrams (add your own screenshots here)
├── .env.example
└── README.md
```

See `backend/app/` for the full breakdown: `models/`, `routes/`, `services/`, `utils/`.

---

## Running it locally

Requires Python 3.10+.

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Open **http://localhost:5000** — the Flask app serves both the API and the frontend.

On first run, a demo admin account is created automatically:

```
Email:    admin@optiload.dev
Password: Admin@123
```

By default the app uses a local SQLite database file (`backend/optiload.db`) — no setup required.

### Running tests

```bash
cd backend
python -m unittest discover -s tests -v
```

---

## Switching to MySQL

By default OptiLoad uses SQLite (zero setup). To store data in MySQL instead:

### 1. Install MySQL
If you don't already have it:
- **Windows**: install [MySQL Community Server](https://dev.mysql.com/downloads/installer/) (or use MySQL Workbench's bundled installer), or install [XAMPP](https://www.apachefriends.org/) which includes MySQL.
- **Mac**: `brew install mysql`
- **Linux**: `sudo apt install mysql-server` (or `mariadb-server`, which is fully compatible)

Make sure the MySQL service is running (Windows: check the "Services" app for "MySQL"; XAMPP has a start button in its control panel).

### 2. Create the database and tables
From a terminal, with MySQL running:
```bash
mysql -u root -p < database/schema.sql
```
Enter your MySQL root password when prompted. This creates the `optiload_db` database and all 5 tables (`users`, `containers`, `cartons`, `optimization_results`, `optimization_items`).

> If you don't have the `mysql` command available on Windows, you can instead open **MySQL Workbench**, connect to your server, open `database/schema.sql`, and click the execute (lightning bolt) button.

### 3. Point OptiLoad at MySQL
In the `backend/` folder, copy `.env.example` (found in the project root) into `backend/.env`, then edit the `DATABASE_URL` line with your real MySQL username/password:
```
DATABASE_URL=mysql+pymysql://root:YOUR_MYSQL_PASSWORD@localhost:3306/optiload_db
```
The app loads `.env` automatically on startup — no manual `export`/`set` needed.

### 4. Run it
```bash
cd backend
pip install -r requirements.txt
python run.py
```
On startup the app connects to MySQL and creates any missing tables automatically (in case you skipped step 2). Every container, carton, and optimization result you create from here on is stored in the `optiload_db` MySQL database — you can verify with:
```sql
USE optiload_db;
SELECT * FROM users;
```

**This was tested end-to-end** against a real MySQL/MariaDB server before shipping: register → login → create container → add cartons → run optimization all persist correctly to MySQL tables with proper foreign keys.

---

## Deployment

**Render / Railway**
- Root directory: `backend`
- Build command: `pip install -r requirements.txt`
- Start command: `python run.py` (or `gunicorn run:app` if you add `gunicorn` to requirements.txt for a production WSGI server)
- Environment variables: `SECRET_KEY`, `FLASK_ENV=production`, and `DATABASE_URL` if using a managed MySQL instance.

**PythonAnywhere**
- Upload the `backend/` folder (and `frontend/` alongside it, since Flask serves it as static files).
- Set the WSGI file's application to point at `app:create_app()`.
- Add a MySQL database via PythonAnywhere's dashboard and set `DATABASE_URL` in a `.env` file (loaded via `python-dotenv`, already in requirements.txt).

**GitHub**
- Standard `git init`, commit, push. `.gitignore` already excludes the local SQLite DB, logs, and `.env`.

---

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Create account |
| POST | `/api/auth/login` | Log in |
| POST | `/api/auth/logout` | Log out |
| GET | `/api/auth/me` | Current user |
| GET/POST | `/api/containers` | List / create containers |
| GET/PUT/DELETE | `/api/containers/:id` | Manage one container |
| GET/POST | `/api/containers/:id/cartons` | List / add cartons for a container |
| PUT/DELETE | `/api/cartons/:id` | Update / remove a carton |
| POST | `/api/optimize/:container_id` | Run the packing algorithm |
| GET | `/api/results` | Optimization history |
| GET | `/api/results/:id` | One result, with placement detail |
| GET | `/api/results/:id/export/pdf` | Download PDF report |
| GET | `/api/results/:id/export/excel` | Download Excel report |
| GET | `/api/admin/stats` | System-wide stats (admin only) |
| GET | `/api/admin/users` | All users (admin only) |

---

## Known limitations / future work

- EP-FFD is a fast heuristic, not an exact solver — for very tight, uniform-carton loads a specialized layer-building algorithm can beat it slightly.
- Single container per optimization run; multi-container / multi-drop support would be a natural v2 feature.
- No real-time 3D viewer of the placement plan yet (the position data is already stored — a Three.js viewer could be added on top).
- Profile editing (name/email/password change) is read-only in this version.
