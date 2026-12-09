# Contributing

1. Fork, branch, and keep changes small and testable.
2. Run the suite before every commit: `python -m unittest discover -s tests`.
3. If you add a tool, add a test that proves both the happy path and one rejection path.
4. Do not add network calls to the server. It must stay a local stdio process.
5. Do not commit personal data: no real archives, no memory roots, no user notes.
6. Format: Python stdlib only for the server; no new runtime dependencies without discussion.
