# Contributing

Clone the repository. Move into the directory on your terminal.

Install dependencies for development.

```sh
make bootstrap
```

Install pre-commit to run a battery of automatic quick fixes against your work.

```sh
uv run pre-commit install
```

Run the code checks, then the tests.

```sh
make check
make test
```

Run everything CI runs with `make verify`.

The Jupyter notebooks need extra packages. Install them with
`uv sync --group notebooks`.
