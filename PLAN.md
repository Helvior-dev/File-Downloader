# Plan

| Order | Task | Depends on | Verification |
|---|---|---|---|
| 1 | Document current download behavior and limits. | — | Compare `SPEC.md` with the CLI, README and offline tests. |
| 2 | Verify naming, streaming, collisions and interruption when behavior changes. | — | Run `python -B -m unittest discover -s tests -v` in the project virtual environment. |
| 3 | Optionally validate the CLI against a controlled HTTP server. | 2 | Use a disposable download directory, compare file bytes and verify progress with and without a known total size. |

Independent: 1 and 2. No new features are scheduled.
