# OSS BENCHMARK — Sahasrara memory vs the high-star projects (2026-12-09)

Checked against the top memory MCP servers by stars (mcptools.si ranking, Nov 2026):
Hindsight 60k, **Engram 7.9k**, **Basic Memory 4.5k**, **MCP Memory Service 2.1k**, Supermemory 1.7k,
Nocturne 1.4k, Kody 930, Private Journal 466. Ours: **0 stars, new**.

## What the leaders have that we did not
| capability | Basic Memory (4.5k) | MCP Memory Service (2.1k) | ours (before) | ours (now) |
|---|---|---|---|---|
| CI on push/PR | GitHub Actions, matrix | GitHub Actions | **none** | **added** (3 OS x 3 Python) |
| README badges | MCP toplist, license, PyPI, Python, tests, Ruff | website, license, PyPI, Python | none | **added** (tests, license, Python, MCP) |
| `mcp-name` marker | yes | yes | no | **added** |
| Published package | PyPI | PyPI | no | no (bundle plugin, not a package) |
| Docs site | yes | yes | no | no (docs/ in repo) |
| Docker/one-command serve | no | yes | n/a (stdio plugin) | n/a |
| Semantic/vector search | yes | yes | **no** (keyword + provenance) | no (documented limit) |
| License | AGPL-3.0 | Apache-2.0 | - | MIT |

## Honest position after the gaps
- **Not competing on features**: they have embeddings, REST, dashboards, OAuth. We have a 0.1 MB stdlib
  plugin with append-only provenance. Different category.
- **What is genuinely distinctive**: source priority with `origin` classes, corrections that supersede
  without deleting, hash-linked checkpoints, and a portable installer. None of the leaders advertise
  supersede-history as a first-class primitive.
- **What blocks a listing**: curated lists require CI green + clear install + license + maintenance signal.
  CI and badges now exist; the maintenance signal is a matter of time.

## How to get a high-star project to look at it (realistic routes)
| route | effort | what to do |
|---|---|---|
| **curated list PR** (best-of-mcp-servers, awesome-mcp-servers) | 1 PR each | add one alphabetical line with repo URL + one-sentence description; follow their CONTRIBUTING rules |
| **mcptools.si / mcptoplist** submission | form/PR | they index by stars + metadata; mcp-name marker helps |
| **upstream review** (modelcontextprotocol/servers issue) | 1 issue | ask for feedback on the bundle format, not for a merge |
| **direct maintainer ask** | 1 issue in their repo | not recommended: unsolicited review requests are usually closed |

## Recommendation
1. Let CI run green on the public repo (badge becomes real).
2. Open 1-2 curated-list PRs with the exact one-line entry (drafts below).
3. Do not ask a maintainer to 'review' the repo cold; contribute a small fix to their project first if a
   relationship is wanted.

## Draft list entry (one line)
```
- [Sahasrara memory](https://github.com/IQ16Elina/sahasrara-memory) - Local, source-aware durable memory for DeepSeek Harness; stdlib-only MCP server with revisions, corrections and hash-linked checkpoints.
```