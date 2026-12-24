# Dependencies & Environment Catalogue

Every library installed in the project's two virtual environments — `.venv-win` (Windows, Python 3.14.5) and `.venv-wsl` (WSL/Linux, Python 3.12.3) — split into **three tiers** so that the cross-platform code libraries stay separate from the Windows-specific development tooling. The two environments share the same Tier A versions wherever a wheel exists for both; the differences are documented in the **WSL / Linux environment** section below.

## Classification Rule

| Tier | File(s) | What it means |
| --- | --- | --- |
| **A — Fundamental / All-Rounder** | `requirements.in` → `requirements.txt` | Libraries **imported by project code** (scripts, notebooks, tests). Ship cross-platform wheels, usable on any OS and in any kind of software. |
| **B — Windows Dev Kits** | `requirements-win_dev.in` → `requirements-win_dev.txt` | Tooling that turns this machine into a **development workstation**: notebook/kernel stacks, REPL, type-checker, Windows terminal bridges. |
| **C — Packaging & Build Toolchain** | *(unpinned — managed by pip itself)* | The tools that install, compile, and update Tiers A and B. |

> The compiled `.txt` files are the **complete frozen inventory** (dependency closures, exact pins).
> `DEPENDENCIES.md` documents the *meaningful* (declared) packages per tier; the full transitive
> set for each tier lives in its compiled file (regenerate them with `requirements_sync.py`,
> adding `--platform wsl` for `requirements-wsl.txt` — see **Keeping Requirements Current** below).

---

## Tier A — Fundamental / All-Rounder Libraries

Declared in `requirements.in` (20 packages):

| Library | Pinned | Purpose |
| --- | --- | --- |
| `numpy` | 2.5.5 | Numerical array/matrix core beneath the whole data-science stack |
| `pandas` | 3.1.2 | Tabular `DataFrame`/`Series` analytics |
| `scipy` | 1.18.1 | Scientific computing (stats, linear algebra, optimisation) |
| `scikit-learn` | 1.10.0 | Machine learning (recommenders, `OutlierCapper` transformer, pipelines) |
| `matplotlib` | 3.11.2 | Plotting and figure generation |
| `seaborn` | 0.13.2 | Statistical visualisation on top of matplotlib/pandas |
| `joblib` | 1.6.0 | Model persistence (`.joblib`) and parallel caching |
| `openpyxl` | 3.1.5 | Excel automation (`transactions.py` pipeline) |
| `psycopg2` | 2.9.13 | PostgreSQL driver for the SQL/analytics workflows |
| `requests` | 2.34.2 | HTTP client for scraping and API work |
| `pygame-ce` | 2.5.8 | Community-edition PyGame: alarm clock, TUI/GUI media players |
| `qrcode` | 8.2 | QR-code generation (NOTES.md project list) |
| `pytest` | 9.2.0 | Test runner |
| `pytest-cov` | 7.1.0 | Coverage plugin for pytest |
| `coverage` | 7.18.0 | `coverage[toml]` measurement engine |
| `torch` | 2.15.0 | Deep-learning framework (PyTorch) for DS/ML experiments |
| `beautifulsoup4` | 4.15.0 | HTML/XML parsing for scraping and data collection |
| `flask` | 3.1.3 | Lightweight web framework for serving models/dashboards |
| `pillow` | 13.0.0 | Image processing (PIL) for vision/data pipelines |
| `plotly` | 7.2.0 | Interactive data visualisation |

**Transitive closure** frozen in `requirements.txt`: `certifi`, `charset-normalizer`, `cloudpickle`, `colorama`, `contourpy`, `cycler`, `et-xmlfile`, `fonttools`, `idna`, `iniconfig`, `kiwisolver`, `narwhals`, `packaging`, `pluggy`, `pygments`, `pyparsing`, `python-dateutil`, `six`, `threadpoolctl`, `tzdata`, `urllib3`.

---

## WSL / Linux environment (`.venv-wsl`, Python 3.12.3)

The WSL environment mirrors Tier A at the same versions, plus the machine-learning frameworks that do not ship a Python 3.14 wheel. **TensorFlow is WSL-only for this reason.** PyTorch is installed CPU-only on both platforms (the Lenovo IdeaPad Flex 5 carries only integrated AMD Radeon graphics, so CUDA is not applicable).

| Library | Windows (3.14) | WSL (3.12) | Notes |
| --- | --- | --- | --- |
| `torch` | 2.15.0 | 2.14.1+cpu | CPU build on Windows and CPU-only on WSL; CUDA not applicable (no NVIDIA GPU) |
| `tensorflow` / `tensorflow-cpu` | not available | 2.21.0 | No Python 3.14 wheel; WSL-only. Bundles `keras` 3.15.1 |
| `beautifulsoup4` | 4.15.0 | 4.15.0 | shared |
| `flask` | 3.1.3 | 3.1.3 | shared |
| `pillow` | 13.0.0 | 13.0.0 | shared |
| `plotly` | 7.2.0 | 7.1.0 | shared |
| `numpy` | 2.5.5 | 2.5.4 | shared |
| `pandas` | 3.1.2 | 3.1.0 | shared |
| `scipy` | 1.18.1 | 1.18.1 | shared |
| `scikit-learn` | 1.10.0 | 1.9.1 | shared |
| `matplotlib` | 3.11.2 | 3.11.2 | shared |
| `seaborn` | 0.13.2 | 0.13.2 | shared |

> The WSL environment is driven by `requirements_sync.py --platform wsl`, run with the WSL interpreter: `.venv-wsl/bin/python requirements/requirements_sync.py --platform wsl`. That rewrites `requirements-wsl.txt` from the live `.venv-wsl` installation (the closure of `requirements-wsl.in`) and audits it. The table above compares selected direct libraries, so update its WSL column by hand when one of them changes. Tier B (Jupyter/mypy) tooling is Windows-only dev-kit work; the WSL venv reuses the same packages where present but is not required to mirror Tier B.

## Tier B — Windows Dev Kits

Declared in `requirements-win_dev.in` (7 packages):

| Library | Pinned | Purpose |
| --- | --- | --- |
| `jupyter` | 1.1.1 | Metapackage: JupyterLab + Notebook + Console + Widgets |
| `ipykernel` | 7.4.0 | Python kernel that executes `.ipynb` notebooks |
| `ipython` | 9.19.1 | Rich interactive REPL |
| `pywinpty` | 3.1.2 | **Windows-only** pseudo-terminal bridge (used by `terminado`/Jupyter) |
| `colorama` | 0.4.6 | ANSI colour codes on the Windows console (IPython + qrcode) |
| `mypy` | 2.4.1 | Static type checker for editor/LSP workflows |
| `ruff` | 0.17.6 | Fast Python linting and formatting for the development workspace |

**Transitive closure** frozen in `requirements-win_dev.txt`: Jupyter servers/clients (`jupyterlab`, `notebook`, `jupyter-server`, `nbconvert`, `nbclient`, `nbformat`, `jupyter-core`, `jupyter-client`, `tornado`, `pyzmq`, `terminado` ...), REPL internals (`jedi`, `parso`, `prompt-toolkit`, `stack-data`, `asttokens`, `executing`, `pure-eval`, `matplotlib-inline`), web transport (`httpx`, `httpcore`, `anyio`, `h11`), JSON-schema utilities (`jsonschema`, `referencing`, `rpds-py`, `arrow`, `fqdn`, URI/RFC validators), notebook converters (`nbconvert` stack: `bleach`, `soupsieve`, `jinja2`, `mistune`, `pandocfilters`, `beautifulsoup4`, `tinycss2`, `webencodings`, `defusedxml`), security (`argon2-cffi`, `argon2-cffi-bindings`, `cffi`, `pycparser`), mypy support (`mypy-extensions`, `ast-serialize`, `librt`, `pathspec`, `typing-extensions`), and kernel/widget support (`comm`, `debugpy`, `ipywidgets`, `widgetsnbextension`, `jupyterlab-widgets`, `nest-asyncio2`, `traitlets`, `psutil`).

---

## Tier C — Packaging & Build Toolchain

Installed but intentionally **not pinned** in the requirements files (pip itself manages them):

| Library | Version | Purpose |
| --- | --- | --- |
| `pip` | 26.3 | Package installer |
| `setuptools` | 84.2.1 | `pyproject.toml` build backend |
| `wheel` | 0.48.0 | Wheel archive builder |
| `pip-tools` | 7.7.0 | pip-compile/pip-sync — legacy curators of the frozen files (now superseded by `requirements_sync.py`) |
| `pip-review` | 1.3.0 | Check for and apply package upgrades |
| `build` | 1.6.1 | PEP 517 sdist/wheel builder |
| `pyproject_hooks` | 1.3.3 | Invokes PEP 517 build backends |
| `click` | 8.5.1 | CLI framework used by pip-tools/build |

---

## Shared Bottom Layer

The following packages are pinned in **both** compiled files because both tiers depend on them;
`requirements-win_dev.txt` repeats them under the `-c requirements.txt` constraint so the two tiers
can never diverge on versions:

`certifi`, `charset-normalizer`, `colorama`, `idna`, `packaging`, `pygments`, `python-dateutil`, `requests`, `six`, `tzdata`, `urllib3`

---

## Keeping Requirements Current

One command keeps the whole requirement set in sync with the live environment:

`requirements_sync.py` walks the dependency graph of the **installed** packages and rewrites
the compiled files (`requirements.txt` + `requirements-win_dev.txt` for the default Windows
run, and `requirements-wsl.txt` with `--platform wsl`) to exactly match the as-installed
versions, then audits the result. It is fully offline and deterministic — the audit is always
CLEAN after a run, because a compile can never invent a version that is not actually
installed.

```powershell
# 1. Regenerate BOTH Windows compiled files and re-audit        (offline, safe)
#    (the script lives under requirements/, so the path is relative to the repo root)
.venv-win\Scripts\python.exe requirements\requirements_sync.py

# ... or from VS Code:  Terminal > Run Task > "Sync: Update Requirements"

# 2. Check for + apply package upgrades (needs network), then re-run step 1
pip-review --auto

# 3. Optional second view: snapshot the live environment
.venv-win\Scripts\python.exe -m pip freeze
```

For WSL, run the same script from the repository root inside WSL (it rewrites
`requirements-wsl.txt`):

```bash
.venv-wsl/bin/python requirements/requirements_sync.py --platform wsl
```

**The constant-update loop** (repeat whenever the environment changes):

1. `pip install <library>` into the venv.
2. Declare the *direct* dependency in the right source file:
   - `requirements.in` — libraries imported by project code (Tier A)
   - `requirements-win_dev.in` — development tooling (Tier B)
3. Run `requirements_sync.py` — it pins the new package + its whole closure at today's
   versions in both compiled files and prints a drift report (which tier, which version).
4. Periodically run `pip-review --auto` to pull upgrades, then re-run `requirements_sync.py`
   so the compiled files track the upgraded environment.

**Installing from the frozen files (fresh machine):**

```powershell
.venv-win\Scripts\python.exe -m pip install -r requirements\requirements.txt
.venv-win\Scripts\python.exe -m pip install -r requirements\requirements-win_dev.txt
```

> The classic `pip-compile --no-index ...` commands from older versions of this catalogue are
> **not** a reliable regeneration path: `--no-index` gives pip nothing to resolve from unless a
> `--find-links` source is provided, so `pip-compile` cannot act as the offline source of truth.
> `requirements_sync.py` is the maintained replacement for that workflow.

## Viewing the Environment

```powershell
# List every installed library in this .venv-wsl, one per line with its version (piped table):
.venv-win\Scripts\python.exe -m pip list

# The same, but only packages that have an update available:
.venv-win\Scripts\python.exe -m pip list --outdated

# Details + dependencies of one library (e.g. qrcode):
.venv-win\Scripts\python.exe -m pip show qrcode

# Verify no installed package has a broken/unsatisfied dependency:
.venv-win\Scripts\python.exe -m pip check

# Confirm the environment is healthy and packages import cleanly:
.venv-win\Scripts\python.exe -c "import numpy, pandas, sklearn, matplotlib, seaborn, scipy, openpyxl, psycopg2, requests, pygame, qrcode, pytest; print('all-rounder import OK')"
.venv-win\Scripts\python.exe -c "import jupyterlab, ipykernel, IPython, mypy; print('windows dev-kit import OK')"
```

> `pip list` (without the `python.exe -m` prefix) works too when the .venv-wsl is activated; the
> `.venv-win\Scripts\python.exe -m pip ...` form always targets the correct environment regardless
> of which Python is on the PATH.

