<!-- mcp-name: io.github.IQ16Elina/sahasrara-memory -->
[![tests](https://github.com/IQ16Elina/sahasrara-memory/actions/workflows/tests.yml/badge.svg)](https://github.com/IQ16Elina/sahasrara-memory/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/sahasrara-memory.svg)](https://pypi.org/project/sahasrara-memory/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![MCP](https://img.shields.io/badge/MCP-stdio_server-8A2BE2.svg)](https://modelcontextprotocol.io)

# Sahasrara memory for DeepSeek Harness

A local, source-aware **durable memory** plugin for [DeepSeek Harness](https://github.com/deepseek-ai).
It gives an agent a place to write facts, decisions and corrections, and to recall them later with
provenance - so a long session does not re-litigate work that is already settled.

It is a plugin, not a model change: no weights are touched, nothing in the application binary is
modified, and the server speaks the standard MCP stdio protocol.

## What it is
- **MCP server** (stdlib-only Python) exposing memory tools over JSON-RPC stdio.
- **Host plugin** (small ES module) that adds one ordered system-prompt section.
- **Append-only storage**: notes, corrections and checkpoints as JSONL under a memory root you choose.

## What it is not
- Not a cure for context loss, and not a model upgrade. It is bookkeeping.
- Not a network service. It listens on nothing; it is spawned by the harness.
- Not a place for secrets. Treat the memory root as plain text on disk.

## Install

### Any MCP client (pip)
```
pip install sahasrara-memory
sahasrara-memory --check
```
Then point your client at the command `sahasrara-memory` - see [docs/MCP_CLIENTS.md](docs/MCP_CLIENTS.md)
for Claude Desktop, Cursor and DeepSeek Harness examples.

### DeepSeek Harness (bundled plugin, 2026 bundle format)
1. Copy this directory somewhere stable.
2. Materialise the config for your machine:
   ```
   python install.py --plugin-dir . --check   # verify python/server/workspace paths
   python install.py --plugin-dir .           # writes cordis.patch.yml
   ```
3. In the Desktop app: **Plugins -> Add plugin**, select this directory, enable the row.

The generated `cordis.patch.yml` inserts two rows:
`sahasrara-priority-policy` (host prompt hook) and `sahasrara-memory-connector` (MCP client).

## Tools
| tool | purpose |
|---|---|
| `memory_context` | assembled context: goal, state, notes, archive hits |
| `memory_search` | search archived user messages and notes with provenance |
| `memory_recall` / `memory_remember` / `memory_correct` | durable notes with revision history |
| `memory_reconcile` | compare live profile against the last stored report |
| `memory_checkpoints` / `memory_timeline` | append-only technical checkpoints and note revisions |
| `memory_status` / `memory_dir` / `memory_events` | health, storage location, event log |

## Storage layout
```
MEMORY_ROOT (default: <harness root>/sahasrara_dsh_memory, override SAHASRARA_MEMORY_DIR)
  memory_events.jsonl          append-only event log
  verified_checkpoints.jsonl   hash-linked technical checkpoints
ARCHIVE (default: data/seed_history.json, override SAHASRARA_ARCHIVE_PATH)
  archived direct-user messages: [{"seq":1,"role":"user","text":"..."}]
```
A synthetic `data/seed_history.example.json` is included; the tests use `tests/fixtures/seed_example.json`.

## Tests
```
python -m unittest discover -s tests
```
18 tests: protocol handshake, tool exposure, write/recall/correct revisions, reconciliation,
damaged journal recovery, subprocess restart persistence, provenance, read-only legacy dharma.
Three content-coupled tests are skipped unless you point `SAHASRARA_SEED` at a full archive.

## Honest limits
- Recall quality is keyword + provenance based; there is no embedding model.
- Multi-process concurrency is single-writer by convention, not enforced by a lock server.
- The plugin cannot read the active user message; source priority is a rule, not an enforcement.

## License
MIT - see LICENSE.

## Publishing

Releases are automated: pushing a `v*` tag builds the wheel/sdist and attaches them to the GitHub
release (`.github/workflows/release.yml`). Publishing to PyPI uses **trusted publishing** (OIDC, no
tokens) via `.github/workflows/publish.yml` on a published release.

One-time setup on PyPI: *Your projects -> Publishing -> Add a pending publisher*
(owner `IQ16Elina`, repository `sahasrara-memory`, workflow `publish.yml`, environment `pypi`).

## Engineering notes

- [What we learned: 252 messages, 22 false claims, three measurement bugs](docs/WHAT_WE_LEARNED.md)
