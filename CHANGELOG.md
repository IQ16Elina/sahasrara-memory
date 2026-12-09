# Changelog

## 1.2.1
- PyPI packaging (`pip install sahasrara-memory`) with a `sahasrara-memory` console entry point.
- Generic MCP client support documented (Claude Desktop, Cursor, DeepSeek Harness).
- Memory root defaults to `~/.sahasrara-memory` when installed as a package (bundle mode unchanged).
- CI matrix (3 OS x 3 Python) and a tag-triggered release workflow.

## 1.2.0
- Automatic, deduplicated, hash-linked local technical checkpoints (`memory_checkpoints`).
- `memory_reconcile` against the live Desktop profile.
- Portable install: `install.py` + `cordis.patch.portable.yml` (no hard-coded paths).

## 1.1.0
- `memory_reconcile`; verified in live Desktop sessions.

## 1.0.0
- Initial MCP bundle: memory_context / search / recall / remember / correct / status.
