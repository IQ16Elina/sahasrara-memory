# RELEASE 1.2.0 — open-source checklist (2026-12-09)

## Contents
```
17 tracked files · 139.8 KB working tree · 55.5 KB zip
LICENSE (MIT) · README · CHANGELOG · CONTRIBUTING · SECURITY · .gitignore
install.py · cordis.patch.portable.yml · package.json · index.js
server/sahasrara_mcp_server.py · docs/{DETAIL,ARCHITECTURE}.md · examples/README.md
data/seed_history.example.json · tests/(test + fixtures)
```

## Verification performed
| check | result |
|---|---|
| privacy scan (paths, wallet addresses, names, keys) | **0 hits** |
| clean clone: test suite | **18 tests OK (3 skipped)** |
| clean clone: install.py --check | **CHECK OK** |
| commit identity | generic (`Sahasrara <sahasrara@example.invalid>`), not the machine's global identity |
| initial commit | 7fd12aa |

## What was deliberately excluded
- the real `data/seed_history.json` (106 personal messages) - replaced by a synthetic example
- `sahasrara_dsh_memory/` runtime state and `.dsh` session cache
- `INTEGRATION_STATUS_*.md` internal install notes and any machine-specific paths
- all `.pre_*` / `.before_*` backups and `__pycache__`

## Publish (GitHub)
1. Create an empty repository (no README) on GitHub, e.g. `sahasrara-memory`.
2. Push:
```
cd C:\Users\pc\abrun\sahasrara-oss
git remote add origin https://github.com/<user>/sahasrara-memory.git
git branch -M main
git push -u origin main
```
3. Optional: `git tag v1.2.0 && git push --tags`, then create a release and attach `sahasrara-oss-1.2.0.zip`.

## Decisions the owner must confirm
1. **License:** MIT was chosen as the permissive default; Apache-2.0 or GPL-3.0 are one edit away.
2. **Ownership:** the code came from the local workspace; publishing assumes the owner has the right to
   license it. The memory server contains no third-party code (stdlib only).
3. **Name/scope:** the repo is the plugin, not the five months of engine experiments - those stay private.