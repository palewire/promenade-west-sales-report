# Agent Guide

A small Django project that scrapes condominium sales and listings for Promenade
West in downtown Los Angeles and renders one report page. It also holds the
Jupyter notebooks used for the analysis. It was last worked on by hand in 2019.
It is a project, not a Python package, and it is not released to PyPI.

## Repository Structure

- `buildings/`, `sales/`, `listings/`, `pendings/`: Django apps with the models and scraper commands (`scrapesales`, `scrapelistings`, `scrapependings`).
- `report/`: The page, its templates and the Vega chart definitions.
- `project/`: Django settings and URLs.
- `notebooks/`: The analysis notebooks and a small helper module. Never reformatted by tools.
- `tests/`: Tests. They never touch the network. `tests/settings.py` swaps in an in-memory SQLite database.
- `Procfile`, `release.sh`, `wsgi.py`: The old Heroku setup. Left exactly as it was.
- `pyproject.toml`: Dependencies (uv dependency groups) and tool settings. `uv.lock` pins them.
- `Makefile`: Common development commands.

## Do not touch

- Never publish. This repository has GitHub Pages turned on, served from the `master` branch root. A merge to `master` rebuilds that site and publishes every file in the repository. A person decides when to merge.
- Never edit the notebooks, the fixtures (`buildings/fixtures/`) or the chart files (`report/templates/report/charts/`) as part of tooling work.
- Never change `Procfile`, `release.sh` or deploy behavior without a person's approval.
- Never run the scraper commands while testing. They call a live website.
- Never commit `.env` files, `project/secrets.py` or credentials.

## Development Workflow

```sh
make bootstrap   # Install locked dependencies
make check       # Fast, non-mutating lint, format, type, dependency and workflow checks
make verify      # Checks plus tests
make test        # Tests only
```

Use `make fix` or `make format` only when changes to source files are intended.
`make hooks` may also modify files.

The default branch is `master`, not `main`. Python 3.11 to 3.14 are supported
and CI tests all four, on Django 5.2 (the long-term support release that covers
all four).

### Lint and type suppressions

`make check` includes `make suppression-check`, which compares every `# noqa`,
`# ty: ignore[...]` and `# type: ignore` comment with
`scripts/suppression_baseline.json`. Never add a suppression just to pass a
check. Fix the code first. If one is truly needed, name the rule and give the
reason, and get a reviewer to agree before updating the baseline with
`uv run python scripts/check_suppression_inventory.py --write-baseline --allow-growth`.
Prefer a per-file ignore with a reason in `pyproject.toml`.

The 2019 Django code is exempt from the docstring and annotation rules in
`pyproject.toml`. New code in `scripts/` and `tests/` follows them in full.

### Agent skills

Skills live in `.github/skills/<name>/SKILL.md`. Run `make link-skills` (part of
`make bootstrap`) so Claude Code finds them. `tests/test_skills.py` checks the
layout.

## Worktrees and Parallel Agents

Start new work from the remote copy of `master`:

```sh
git fetch origin master
git worktree add -b my-branch ../my-repo-my-branch origin/master
cd ../my-repo-my-branch
make bootstrap
```

Never branch from local `master`. Edit only the current checkout. Do not run
`git stash`, `git reset`, `git clean`, or `git checkout -- .` in a checkout that
another session may be using. Give each agent its own worktree.

## Change Guidelines

- Write Google-style docstrings for every new function, including private ones, with `Args`, `Returns` and `Raises` where they apply.
- Use short type hints (`list`, `X | None`).
- Keep code, tests and docs in step. Add tests under `tests/` when logic changes, and mock all network calls.
