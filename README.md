<img src=".github/readme-banner.svg" width="100%" alt="ParseLab · Vercel, Docker, Render">

# ParseLab · Deployment edition

[Core project](https://github.com/mujeeb-ali/ParseLab) · [Vercel entry point](index.py) · [Dockerfile](Dockerfile) · [Render configuration](render.yaml)

**Live demo:** [parse-labon-vercell-bbib.vercel.app](https://parse-labon-vercell-bbib.vercel.app/#/overview)

**Built by:** Mujeeb Ur Rehman · Muhammad Yousif · Ahsanullah · Aizaz Mehdi

ParseLab is an interactive compiler front-end laboratory. Its Python engine computes lexer results, Thompson NFAs and subset DFAs, grammar diagnostics, FIRST/FOLLOW sets, LL(1) and SLR tables, parser simulations, parse trees, and end-to-end traces. The React interface makes those results inspectable.

[![ParseLab live pipeline](.github/preview.svg)](https://parse-labon-vercell-bbib.vercel.app/#/overview)

[Open the deployed compiler lab](https://parse-labon-vercell-bbib.vercel.app/#/overview)

## How the Vercel edition works

The frontend build produces the interface. The root Python entry point exposes the backend application, which serves the interface and API from the same deployment.

```mermaid
flowchart LR
A[React build] --> B[FastAPI app]
C[index.py] --> B
B --> D[Interface]
B --> E[API routes]
```

## First experiment

Enter `a(b|c)*` in the automata studio. Test `abcb` and `ba`. The first string starts with the required `a` and continues with allowed symbols. The second fails on the first character. Compare the highlighted transitions before and after DFA minimization.

## What it does

| Bench | Algorithms |
|---|---|
| Automata studio | Regex parser → Thompson ε-NFA → subset-construction DFA → **minimal DFA** (partition refinement, every round explained); live string test with the path highlighted |
| Lexical analysis | Maximal-munch scanner driven by your regex rules, with rule-priority tie breaking, skip rules, positions and error recovery |
| Grammar workbench | FIRST / FOLLOW / nullable by fixed point, diagnostics (direct, indirect and *hidden* left recursion, unreachable / non-productive symbols, unit cycles), plus one-click **left-recursion elimination** and **left factoring** with step-by-step explanations |
| LL(1) parsing | Predictive table with conflict explanations, step-by-step simulation, parse tree that grows as you step, leftmost/rightmost derivations |
| LR parsing | **SLR(1), LALR(1) and canonical LR(1)** automata and ACTION/GOTO tables (LALR shows which LR(1) states it merged), conflict reports, bottom-up trace and tree, plus a **parser-class strip** that checks the grammar against LL(1) / SLR / LALR / LR(1) at once and explains the verdict |
| Time machine | One synchronised trace from source characters → tokens → parser decisions → tree, in LL(1) or SLR(1) mode, with play/pause |

Every parse tree can be exported as **SVG, PNG or LaTeX** (`qtree`) for reports. The **Share** button copies a link that reopens the exact experiment (grammar, input, method), so it can be sent to classmates or a teacher on the same network.

Keyboard: `Ctrl/⌘ + Enter` runs the bench, `←` / `→` step through a trace, `Space` plays or pauses.

## Team and work distribution

ParseLab was built by a team of four. Each member owned one part of the compiler front end from the algorithm to its screen in the interface.

| Member | Area | Engine (`backend/app`) | Interface (`frontend/src/main.jsx`) | Tests (`backend/tests`) |
|---|---|---|---|---|
| **Mujeeb Ur Rehman** | Regex and automata, API, deployment | `core/regex_engine.py`, `main.py` | App shell, Overview, live pipeline, Automata studio | `test_regex.py` |
| **Muhammad Yousif** | Grammar analysis and transformations | `core/grammar.py` | Grammar workbench, themes and styling | `test_grammar.py` |
| **Ahsanullah** | Lexical analysis, LL(1) parsing, parse trees | `core/lexer.py`, `core/ll1.py`, `core/trees.py` | Lexical analysis, LL(1) parsing, tree diagrams and export | `test_lexer.py`, `test_ll1.py` |
| **Aizaz Mehdi** | LR parsing, time machine, experiments | `core/slr.py`, `core/lr1.py`, `core/timemachine.py`, `examples.py` | LR parsing, parser-class strip, Time machine, Experiments | `test_slr.py`, `test_lr1.py` |

**Shared by all four:** integration, cross-module tests (`test_improvements.py`), documentation and the presentation.

## Run locally


```sh
git clone https://github.com/mujeeb-ali/ParseLabonVercell.git
cd ParseLabonVercell
```

Start both terminals at the repository root. For an isolated setup, create your own environment in `.venv-local`. On macOS or Linux activate it with `source .venv-local/bin/activate`. The commands below use PowerShell.

Use Python 3.10 or newer and Node.js 18 or newer.

```powershell
python -m venv .venv-local
.\.venv-local\Scripts\Activate.ps1
pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8001
```

In another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal. Vite listens on all network interfaces and proxies `/api` requests to the local backend on port 8001. Set `PARSELAB_API_TARGET` before starting Vite to use a different backend address. FastAPI also serves `frontend/dist` when a production build is present.

## Open ParseLab on another device on the same Wi-Fi

1. Start the API and frontend using the commands above. Keep both terminal windows running.
2. Find this computer's IPv4 address with `ipconfig` (use the address under the active Wi-Fi adapter, usually `192.168.x.x` or `10.x.x.x`).
3. On the phone or other computer, open `http://<that-ip>:5173` — for example, `http://192.168.1.24:5173`.

Both devices must be on the same local network. If Windows Firewall asks, allow Python and Node.js on **Private networks**. Do not choose Public networks for a home or school Wi-Fi connection.

## Deploy (free, public link)

The included `Dockerfile` builds the React interface and serves it from the Python engine, so the whole app runs as **one web service at one URL**.

**Render (recommended):**
1. Push this repository to GitHub.
2. Go to [render.com](https://render.com) → **New** → **Blueprint** → select the repository → **Apply**. Render reads `render.yaml`.
3. Wait for the first build (~3–5 minutes). Your app will be live at `https://parselab-xxxx.onrender.com`.

Every push to GitHub redeploys automatically. On the free plan the service sleeps after ~15 minutes without visitors; the next visit takes ~30–60 seconds to wake it, so open the link shortly before a demo.

**Vercel (no sleep delay):**
1. Push this repository to GitHub.
2. Go to [vercel.com](https://vercel.com) → **Add New… → Project** → import the repository → **Deploy**. Leave the settings as they are; `vercel.json` configures everything.
3. Your app will be live at `https://<project-name>.vercel.app`.

On Vercel the root `index.py` exposes the FastAPI app as one serverless function, which serves both `/api` and the built interface. Vercel installs the Python packages from the root `requirements.txt` (Python 3.12, from `.python-version`), then the `buildCommand` in `vercel.json` installs and builds the frontend. Do not set a custom Install Command: it replaces the Python install and the app fails to start. Every push redeploys automatically, and there is no 30–60 second wake-up like Render's free plan.

**Any Docker host** (Railway, Fly.io, Hugging Face Spaces, a VPS):

```powershell
docker build -t parselab .
docker run -p 8000:8000 parselab     # open http://localhost:8000
```

The server listens on the `PORT` environment variable when the host provides one.

## Tests

From the repository root with the backend environment active, run the following commands.

```powershell
pip install -r backend/requirements-dev.txt
cd backend
python -m pytest -q
```

## API

Interactive API documentation is available at `http://127.0.0.1:8001/docs`. Health and example endpoints are `GET /api/health` and `GET /api/examples`.
