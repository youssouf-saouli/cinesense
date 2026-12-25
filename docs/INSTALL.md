# Installation guide (beginner friendly)

**English** | [Français](INSTALL.fr.md)

The fastest way is the live demo (link in README). To run it on your computer:

## 1. Prerequisites
| Tool | Version | Download |
|------|---------|----------|
| Python | 3.10 or newer | https://www.python.org/downloads/ (Windows: tick "Add Python to PATH") |
| Node.js | 18 or newer (includes npm) | https://nodejs.org/ (LTS) |

Check in a terminal: `python --version` (or `python3 --version`) and `npm --version`.

## 2. Get the code
Click **Code > Download ZIP** on GitHub and unzip it, or `git clone https://github.com/youssouf-saouli/cinesense.git`.

## 3. Start everything
- **Windows:** double-click `scripts\run.bat`. Two windows open (API and website) and your browser opens http://localhost:5173.
- **macOS / Linux:** open a terminal in the folder and run `chmod +x scripts/run.sh && scripts/run.sh`, then open http://localhost:5173.

The first start takes 1-2 minutes (it installs dependencies). Next starts are fast.

## 4. Use it
Type any username (for example `demo`) in the top bar and click **Log in**. Browse movies, rate and review.

## Manual start (if the scripts fail)
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # Windows: copy .env.example .env
python backend/app.py                 # API on http://localhost:5000
# new terminal:
cd frontend && npm install && npm run dev
```

## Secret keys
On your computer there is nothing to do: a random key is made at each start, so you log in again after a restart.

**On Vercel there is nothing to do either.** The build makes a new random key for each deployment (`buildCommand` in `vercel.json`). It is never in git and nobody sees it. After a new deployment, everybody logs in again.

On another host, set the environment variable `JWT_SECRET_KEY` (32 characters or more): `python -c "import secrets; print(secrets.token_hex(32))"`. Whoever knows this key can act as anyone, so never write it in the code, in a message or in a screenshot. Without a key, the API refuses to start.

`ADMIN_KEY` is optional (16 characters or more, made the same way). With it, the owner can open `/movies/add`, type the key and add films. Without it, nobody can.

## Troubleshooting
| Problem | Fix |
|---------|-----|
| `python` / `npm` is not recognized | Reinstall and enable "Add to PATH", then open a new terminal |
| `Port 5000 already in use` (macOS AirPlay) | Disable AirPlay Receiver in System Settings, or stop the other program |
| `run.sh: permission denied` | `chmod +x scripts/run.sh` |
| Movie list empty / network error | Make sure the API window is running (http://localhost:5000/movies should show JSON) |
| `JWT_SECRET_KEY is missing…` | Start with `python backend/app.py`, or set the key (see *Secret keys*) |
| Reset the demo data | Stop the app and delete the `backend/instance/` folder, then restart |
| PowerShell blocks scripts | Use `scripts\run.bat` (cmd) instead of activating the venv in PowerShell |
