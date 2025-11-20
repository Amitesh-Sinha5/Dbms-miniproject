# BookCircle GUI

Lightweight Tkinter front-end for the BookCircle app, bundled with a starter SQLite schema so you can iterate on UI and data in one place.

## Features

- Tkinter window scaffold with "Add Book" and "View Library" call-to-action buttons.
- `db/bookcircle.sql` seeds a `books` table for quick prototyping.
- `fix_tk_and_run.sh` helper script (macOS) that fixes Tk permissions before launching the GUI.
- Minimal dependency footprint (std-lib + Tkinter).

## Requirements

- Python 3.9+ with Tkinter preinstalled (default on macOS).
- Optional: `sqlite3` CLI if you want to inspect the schema manually.

## Quick Start

```bash
# 1. Create a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install dependencies (currently std-lib only, but keeps workflow consistent)
pip install -r requirements.txt

# 3. Launch the GUI
python app.py

# Optional macOS helper (repairs Tk permissions + runs app)
./fix_tk_and_run.sh
```

## Database

- Canonical schema lives in `db/bookcircle.sql`.
- Load it into SQLite with `sqlite3 bookcircle.db < db/bookcircle.sql` if you want a local database file.
- Extend the schema before wiring real CRUD actions to the GUI buttons.

## Project Structure

```
bookcircle-gui/
├─ app.py                  # Tkinter entry point
├─ requirements.txt        # Python deps placeholder
├─ db/
│  └─ bookcircle.sql       # SQLite schema seed
├─ fix_tk_and_run.sh       # macOS helper script
└─ README.md               # Project guide (this file)
```

## Publishing to a New GitHub Repository

This folder is already initialized as a git repository (`main` branch). To push it to a brand-new GitHub repo:

```bash
git status -sb                      # sanity-check working tree
git add .                           # stage everything
git commit -m "Initial commit"      # create the first snapshot
git remote add origin <git-url>     # e.g., https://github.com/<user>/bookcircle-gui.git
git push -u origin main             # publish main branch
```

Replace `<git-url>` with the remote you created on GitHub. Subsequent pushes only need `git push`.

## Next Steps

- Hook the "Add Book" and "View Library" buttons to actual dialogs backed by SQLite.
- Flesh out the schema with additional tables (authors, genres, lending history).
- Add unit tests or CI linting before expanding feature scope.
