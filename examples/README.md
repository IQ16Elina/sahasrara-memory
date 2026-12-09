# Examples

```
# write a decision, then correct it
memory_remember  {"kind":"decision","key":"storage","value":"JSONL append-only"}
memory_correct   {"key":"storage","value":"JSONL append-only, corrections supersede"}

# recall with revision history
memory_recall    {"key":"storage"}

# search the archive with provenance
memory_search    {"query":"storage layout","limit":5}

# assembled context for a new turn
memory_context   {}
```

A `memory_status` call returns counts, the memory root, and whether the legacy saved state is present.
