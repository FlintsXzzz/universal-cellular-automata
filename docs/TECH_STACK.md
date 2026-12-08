# Tech Stack

Everything below is installed and verified on this machine. Versions are the ones
actually present, not aspirations.

## Host environment (measured, not assumed)

| Item | Value | How verified |
| --- | --- | --- |
| OS / arch | Linux x86_64 | `uname -m` |
| Node | v24.21.0 | `node -v` |
| npm | 11.19.0 | `npm -v` |
| Python | 3.14.4 | `python3 -V` |
| pip | 25.1.1 | `pip -V` |
| uv | 0.13.1 | `uv --version` |
| Free disk | ~923 GB | `df -h` |
| Network | reachable (npm + PyPI) | `npm ping`, wheel index query |

The original brief assumed an ARM64 Android tablet. That is **not** this machine;
this is an x86_64 Linux desktop. The mobile-first constraint is therefore honoured
in the *product* (the web studio is designed for touch and narrow viewports and is
tested at tablet dimensions), not by the build host being a tablet.

## Python engine

| Component | Choice | Rationale |
| --- | --- | --- |
| Language | Python 3.14 | Available; type hints throughout |
| Numerics | NumPy | Vectorised neighbour accumulation via strided slicing; no per-cell Python loops on the synchronous path |
| Tests | pytest | Parametrised over the fixture manifest |
| Rendering | matplotlib (Agg) | PNG frames, GIF via `PillowWriter`; Agg is mandatory because this host has no display |
| Env | `python/.venv` | System Python has no NumPy; a venv keeps the toolchain reproducible |
| Packaging | PEP 621 `pyproject.toml`, setuptools | Console script `uca` |

No SciPy, no Numba, no Cython. The engine is pure NumPy plus the standard library.
Anything that would need a compiled extension was rejected to keep install trivial.

## Web studio

| Component | Choice | Rationale |
| --- | --- | --- |
| Language | TypeScript (strict) | The engine must be provably typed against the shared model schema |
| UI | React 18.3.1 | Component model fits the panel/dashboard layout; this is the version actually installed |
| Build | Vite | Fast dev server, native ESM, static build output |
| Renderer | Canvas 2D | The grid is a bitmap; 2D canvas with `ImageData` beats DOM or SVG by orders of magnitude at 100k cells |
| Tests | Vitest | Same transform pipeline as the app, so tests import the real modules |
| State | Plain modules + React state | No Redux/Zustand: the simulation object owns its own state, React only mirrors it |

**No GPU acceleration.** WebGL/WebGPU is not implemented. The renderer is Canvas 2D
and the simulation loop is single-threaded typed-array code. The optional Web Worker
offload is described in `ARCHITECTURE.md` as a designed-but-unshipped optimisation,
and it is labelled as such everywhere it appears.

## Shared contract layer

| Artifact | Format | Consumer |
| --- | --- | --- |
| `docs/SEMANTICS.md` | Markdown, normative | Both engines |
| `shared/schemas/model.schema.json` | JSON Schema 2020-12 | Validation, editor tooling |
| `shared/models/*.json` | JSON | Both engines, both UIs |
| `shared/patterns/*.json` | JSON | Both engines |
| `shared/fixtures/**` | JSON (flat row-major arrays) | Python pytest + Vitest |

The fixtures are the cross-language oracle. They were produced by an **independent
naive implementation** (`scripts/reference_impl.py`) that shares no code with either
engine, so agreement between three implementations is meaningful evidence rather
than a tautology.

## Deliberate exclusions

- No database, no server, no accounts. Both deliverables run locally.
- No TypeScript/Python code generation from one source. The duplication is
  intentional: an independently written second implementation is what makes the
  cross-language test meaningful. A transpiled port would test the transpiler.
- No Docker. Nothing here needs a container; the install is `npm install` and a venv.
