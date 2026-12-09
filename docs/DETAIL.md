# Sahasrara memory for DeepSeek Harness

An external, source-aware memory connection. It is not a change to the model's neural weights or an automatic cure for lost context.

The bundle contains two Host entries: an additive project-memory priority prompt section, plus an official MCP client connection to the local server. It does not replace the system prompt or change the app executable.

**What it does**

- Searches the imported direct-user history and one attributed tool report from the Sahasrara V25 project.
- Stores new facts, decisions, goals and corrections in a separate append-only local JSONL file that survives app restarts.
- Shows saved legacy project state with lower authority than current direct user messages.
- Exposes nine tools: `memory_status`, `memory_context`, `memory_reconcile`, `memory_checkpoints`, `memory_search`, `memory_recall`, `memory_timeline`, `memory_remember`, and `memory_correct`.
- Automatically appends a hash-linked checkpoint when locally observed Desktop profile state or note-correction linkage changes. Repeated status calls do not create duplicate events. `memory_checkpoints` shows technical observation history.
- Checkpoint errors are reported separately, without falsely failing an already-saved memory correction or preventing status observations. A hash chain detects accidental modification but is not a digital signature or proof of arbitrary experiments.
- Reconciles current Desktop plugin enablement with outdated installation documents, and shows which stored correction superseded a previous note.

**Limitations**

- The imported archive is a fixed snapshot (105 real user utterances, one tool result). New chat messages are **not automatically written** to Sahasrara memory; the model must use the memory write/correction tools.
- New memory entries are marked as tool-written assertions, not authenticated new user messages.
- The priority instruction is advisory to the model; the small `qwen2.5:1.5b` test model can still contradict it. Validate important decisions independently.
- Local role labels and retrieval help the model reason about ordering, but model responses can still be wrong. Never promote a tool report to a user's direct instruction.
- The original `SAHASRARA_AI_STATE.json` is read only and remains unchanged; its Bitcoin Puzzle #71 dharma is shown as historical saved state, not a new instruction.

This bundle is installed and enabled in the RAMDEV Desktop profile as of 21 November 2026. In a fresh Desktop chat, test `mcp__sahasrara__memory_checkpoints`; if the new V1.2 tool has not loaded, use the normal plugin reload or reopen the app. To verify persistence, remember a harmless unique fact in one session and retrieve it in a second fresh session.

All storage is local under the user's `default-workspace/sahasrara_dsh_memory/`. The plugin has no API key and sends no data to a separate memory cloud; the current DeepSeek Harness model may still receive retrieved memory when it uses the tools.
