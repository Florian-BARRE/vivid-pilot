# Contributing

Issues and pull requests are welcome. The conventions of the repository are in
[AGENTS.md](AGENTS.md), the design in [docs/architecture.md](docs/architecture.md).

## Setup

```bash
uv sync --locked              # Python tools and Home Assistant's test harness
cd frontend && npm ci         # the panel
```

## Layout

| Path | Role |
|---|---|
| `custom_components/vivid_pilot/` | The integration (what HACS installs) |
| `├── __init__.py` | Thin entry point: builds and starts `PilotRuntime` |
| `├── runtime.py` | Composition root: builds every object with injected settings |
| `├── const.py` | Constants only |
| `├── config_flow.py` | One confirmation step; settings live in the panel |
| `├── storage/` | `PilotStore` — the only persistence point (`.storage/vivid_pilot`) |
| `├── panel/` | `PanelRegistrar` — serves the bundle, adds the sidebar panel |
| `├── house/` | `HousePackageView` — serves the house packages of the 3D card to signed-in users |
| `├── api/` | `PilotWebsocketApi` — commands called by the panel, administrators only |
| `├── tree/` | Categories, `CategoryDetector`, `TreeBuilder`, live `PilotTree` (all → room → category → entities), `LabelBuilder` (label groups) |
| `├── nodes/` | `NodeKey` (all / room / label / category), `NodeSettings`, `NodeMembers` (group and memory members) |
| `├── power/` | `PowerModel`: measured, WLED and nominal sources, no double counting |
| `├── memory/` | `MemoryEngine`: per-node debounced capture, persistence, restore |
| `├── control/` | `GroupController`: turn a node on (restore) / off |
| `├── messaging/` | `GroupMessenger`: one message to every member of a label group; the only code that knows the mobile app |
| `├── entities/` | `EntityCatalog` (what to generate), `EntityKind` (the kinds, public), `EntitySync`, entity classes; platform files (`light.py`…) only register |
| `├── frontend/` | Built panel bundle (generated, not committed) |
| `frontend/` | Panel sources (Lit + TypeScript + Vite) |
| `tests/` | pytest with `pytest-homeassistant-custom-component`; `support/` shared test code, `structure/` guards, new tests at the path of what they test (`tests/api/…`) |
| `scripts/` | Release helpers (`check_versions.py`) |
| `docs/` | Architecture and module documentation |

A new module gets its own sub-package under `custom_components/vivid_pilot/` with a facade `__init__.py`
(`__all__`), is built in `runtime.py`, and declares what it may import in
`tests/structure/imports/test_layers.py` and in the layers of [docs/architecture.md](docs/architecture.md).
A test sits at the path of what it tests (`tests/api/…` for `custom_components/vivid_pilot/api/`); a test of
a root module (`runtime.py`, `language.py`, the setup) sits at the root of `tests/`.

## Before a pull request

```bash
uv run ruff check . && uv run ruff format --check .
uv run python scripts/check_versions.py
uv run pytest
cd frontend && npm run lint && npm run format:check && npm test && npm run build
```

The CI runs the same checks, plus hassfest and the HACS validation.

## Releases

Bump the version in `manifest.json`, `pyproject.toml` and `frontend/package.json`, turn the
`## [Unreleased]` entries of [CHANGELOG.md](CHANGELOG.md) into `## [X.Y.Z] - YYYY-MM-DD`
([Keep a Changelog](https://keepachangelog.com/en/1.1.0/)), and merge on `main`: the release (`vX.Y.Z`, with
the zipped integration) is published automatically once the checks pass. Without a changelog entry for the
version, nothing is published. A pre-release version (`0.8.0-beta.1`) is published as a pre-release.

## Pictures

The screenshots and headers of the documentation come from the real panel on a
demo home: see [docs/design/README.md](docs/design/README.md).
