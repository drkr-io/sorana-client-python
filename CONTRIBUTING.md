# Contributing to Sorana for Python

Use [GitHub Issues](https://github.com/drkr-io/sorana-client-python/issues) for bugs and proposals. Include your Python version, client and engine revisions, and a minimal reproduction with synthetic data. Keep transcripts, credentials, and media keys out of reports. For vulnerabilities, follow [SECURITY.md](SECURITY.md) instead.

## Run the checks

Use Python 3.11 or newer and [uv](https://docs.astral.sh/uv/). From the repository root, run the same checks as CI:

```sh
uv sync --locked
uv run ruff format --check .
uv run ruff check .
uv run pytest -q -m 'not integration'
```

For connection, replay, or protocol changes, also run the [integration tests](tests/test_integration.py). They exercise the echo agent over a Unix socket and mutual TLS, including restart and resume over the socket. They use scripted fake providers, not external speech services.

```sh
uv run pytest -q -m integration
```

The tests build `./cmd/sorana` with Go from a sibling [engine checkout](https://github.com/drkr-io/sorana) at `../sorana`. Set `SORANA_ENGINE_DIR` for another checkout or `SORANA_BIN` to the absolute path of a prebuilt daemon. Without a binary, the tests skip if Go or the checkout is missing.

## Regenerate protocol stubs

[ENGINE_COMMIT](ENGINE_COMMIT) pins the engine revision supplying `proto/`. Make sure the engine clone contains that commit. With Go and uv installed, run one of these commands from the client root:

```sh
scripts/generate.sh  # uses ../sorana/.git
# Or, for a different clone:
ENGINE_GIT=/path/to/sorana/.git scripts/generate.sh
```

The [generator](scripts/generate.sh) replaces `src/sorana_client/_gen` and rewrites imports to be package-relative. Never edit generated files by hand. [buf.gen.yaml](buf.gen.yaml) uses local plugins: `grpcio-tools==1.71.0` emits messages and type stubs compatible with the protobuf 5.29 minimum, while `grpcio-tools==1.84.0` emits gRPC stubs matching the runtime. No Buf registry login is needed.

To update the protocol, put the full engine commit hash in `ENGINE_COMMIT`, regenerate, and include the pin and generated changes together. For an uncommitted engine change, temporarily use `pending` in `ENGINE_COMMIT` and set `ENGINE_DIR` to the engine working tree (default `../sorana`). Replace `pending` with the final hash and regenerate before opening a PR.

## Open a pull request

Send a focused [pull request](https://github.com/drkr-io/sorana-client-python/pulls) against `main`. Link the issue, describe the effect on agents, and list the checks you ran, including any skipped integration tests. Cover behavior changes with a test and update the README or echo example when usage changes.
