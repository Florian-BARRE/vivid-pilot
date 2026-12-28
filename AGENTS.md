# Vivid Pilot

Home Assistant integration, shipped through HACS: it sorts the home by room and by kind and builds the groups,
aggregates, power and lighting memories that [Vivid Cards](https://github.com/Florian-BARRE/vivid-cards) shows.
Run, test and install: [`README.md`](README.md).

<!-- ai-dev-kit:begin public - common block, public variant (no workplace reference), written by kit project check --fix --public from the kit's template; change the template, never this copy -->
## How work is done here

- **Memory, always**: before any work, load `workspace`, `workspace-tree` (where the subject belongs) and `brain-memory`, read the directives and recall this project's tag (given by the lead's
  spec, never written in this public repository).
  A worker retains nothing and reports what lasts to its lead; alone with the owner, retain it.
- **Writing code**: load `code-cycle` (Developer part) and `coding-standards`.
- **Reviewing a merge request**: load `code-cycle` (Reviewer part) and `coding-standards`.
- **Results and questions** go to whoever gave you the task.
- The project's own rules follow below: they add to the skills, they never repeat them.
<!-- ai-dev-kit:end -->

## Checks

- Fast (before every push): `uv run ruff check . && uv run ruff format --check . && uv run pytest` (lint, format,
  every test with the structure guards; under a minute) and `uv run python scripts/check_versions.py`.
- Full (before a merge, when the panel changed too):
  `cd frontend && npm run lint && npm run format:check && npm test && npm run build`. CI runs both.
- The structure guards alone: `uv run pytest tests/structure`. An exemption is one named line in the guard.

## Commands

A new worktree has no dependency installed and nothing running. A worker runs these only when its task needs them,
and removes what it installed before it reports:

- Prepare (install dependencies): `uv sync --locked`, and `cd frontend && npm ci` for the panel.
- Nothing to start or stop: the tests bring their own Home Assistant. Never touch a real instance.

## Rules of this project

- Read [`CONTRIBUTING.md`](CONTRIBUTING.md) before changing the code: the layout, where a module and its tests go.
- Code, comments, identifiers and commit messages in English ([Conventional Commits](https://www.conventionalcommits.org/));
  every text shown to the user goes through translations (`strings.json`, `translations/`, the panel's `i18n/`),
  in English and in French.
- Rooms come from area membership, never from entity ids or names; label groups come from Home Assistant labels
  and never feed the home's totals; only the notification, position and battery of a phone are read. Roles come
  from the registries (platform, device class, supported features).
- Generated entities follow the tree of [`docs/architecture.md`](docs/architecture.md), use the `vivid_pilot_`
  prefix, belong to a virtual device per room, and keep stable `unique_id`s (`<area_id>__<category>__<kind>`).
- The card contract is public: Vivid Cards reads `vivid_pilot_node`, `vivid_pilot_kind` (`EntityKind`) and the
  attributes of `docs/reference/entities.md`. Adding is free; renaming or removing a kind, a category or an
  attribute means changing Vivid Cards too: say so in the pull request and the changelog.
- Websocket commands are for administrators (`require_admin`), like the panel; a new command is added to
  `tests/api/test_websocket.py`. So is erasing a memory (`vivid_pilot.forget`); saving and restoring are open
  to every user, and a call without a user (an automation) always passes.
- Imports go down the layers of `docs/architecture.md`, through facades; only `runtime.py` assembles, settings
  are injected through constructors. Logs narrate `START <operation> (key=value)` / `END …`, no secrets.
- Tooling, on purpose: the standard `logging` module (users set levels in `configuration.yaml`) and no extra
  runtime requirement; uv is for the dev tools only.
- This repository is public: no personal data (names, real device or entity ids, addresses, positions, tokens)
  in code, demo data, tests or documentation: examples are made up.
- Authorship: commits and PRs show only **Florian Barre** (`94544310+Florian-BARRE@users.noreply.github.com`),
  `commit.gpgsign false`. No agent signature in this repository: no `Agent:` trailer, no co-author trailer,
  no mention of Claude or of any assistant, no session link or "Generated with" line, in a commit or a PR.
- Work on a branch of its own, never on `main`; merge to `main` only after the owner has validated the real
  rendering.
- The version lives in `manifest.json`; `pyproject.toml` and `frontend/package.json` match it. On `main`, a new
  version with its `CHANGELOG.md` entry publishes a release (`auto-release.yml`): change it only with the owner's
  agreement. A change of a workflow in `.github/` is the owner's to merge.

## Documents

[`docs/README.md`](docs/README.md) is the index: the concepts, the guides, the reference of entities, the
[architecture](docs/architecture.md). The changelog is [`CHANGELOG.md`](CHANGELOG.md).
