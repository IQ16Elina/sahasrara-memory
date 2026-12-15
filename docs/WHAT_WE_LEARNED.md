# 252 messages, 22 false claims, and three measurement bugs that looked like stalls

*What we built, what we refuted, and two small tools that came out of it — 2026-12-15*

## What this is

Over five months this project ran a 252-message A/B test, built a secp256k1 interval-DLP engine, wrote
and then disproved several of its own claims, and finally shipped two small open-source tools.
This post records the parts that are still true, and the parts we had to retract.

Two packages are live on PyPI:

- [`sahasrara-memory`](https://pypi.org/project/sahasrara-memory/) — a local, source-aware durable
  memory MCP server for DeepSeek Harness and any MCP client. stdlib-only, 18 tests.
- [`agent-evidence-gate`](https://pypi.org/project/agent-evidence-gate/) — **`evgate`**, mechanical
  evidence checks for agent output: presence, relevance, a tamper-evident claim ledger, and a
  false-claim regression scan.

## The run

252 real prompts were sent to two agents in parallel. One had no protocol; one was asked to maintain a
GOAL-ANCHOR line and a GOAL/ACTIVE/DONE/SUPERSEDED ledger. Both produced working code and verified results.

Measured on disk afterwards:

| | control | protocol arm |
|---|---:|---:|
| files produced | 1,113 | 602 |
| disk | 661 MB | 3.7 GB |
| verified engine results | 6x 70-bit solves, real puzzle #60 | 60-bit at 0.999x expected work, 2^32 nonce scan, five exposed pubkeys recovered |

Then we checked whether the protocol was actually followed. It was not.

**The number we reported for most of the run was wrong.** We claimed "GOAL-ANCHOR 0/252 vs 252/252";
a grep across every artifact returns **0 hits in both arms**. The protocol had been measured in an earlier
run and the result carried over without re-measurement. The ledger had also drifted from a state machine
into free-form notes. That correction is the single most useful output of this post.

## The engine, and its wall

The kangaroo engine was verified end to end:

- real puzzle #60 solved in 81.7 s, VERIFY TRUE, in range;
- six 70-bit interval solves, 171-481 s, K 0.67-1.63;
- fresh 60-bit key found at 0.999x the theoretical expected work;
- two-phase speedup 61x neutral / 186x online;
- u256 offsets give 100% interval coverage up to 256 bits.

And then it hit the wall, from both sides:

- **#71** (no pubkey): 2^70 address search, ~7.4M years at 5 M keys/s;
- **#140-#160** (pubkey exposed): 2^69.5 kangaroo hops, 1.32M years on this CPU, ~3.3 years on 1000 GPUs;
- the smallest funded pubkey-exposed target is #140, because **#135 was solved in July 2026** and its prize is gone.

No amount of engineering changes those numbers. We looked for shortcuts and found measurement bugs.

## What we refuted (including our own claims)

1. **GOAL-ANCHOR protocol compliance** - 0/252, as above. Our metric, not their behavior, was wrong.
2. **"70-bit solved"** - true only for offsets below 2^63 (int64) and later 2^127 (int128); fixed with u256 offsets.
3. **"3-way is 1.5x better"** - a matched A/B showed it is **1.5x worse** (K 2.79 vs 1.81). Default is 2-way.
4. **"K = 1.36/1.66"** - a saturated DP table artifact; a `ldexp` integer truncation made K look 5.66x smaller than it was.
5. **A 243-file wallet-research corpus** - 105 files hash the key *string* instead of hash160(pubkey), 172 score only a prefix, 16 use the target's own characters as "predictable positions". Honest re-verification: 1/40 and 3/40 against a chance baseline of 2.5/40.
6. **Genetic algorithms** - parent-child fitness correlation 0.0099, and GA best 10/40 vs random 11/40. No gradient exists to exploit.
7. **Entropy "anomalies"** - 3.82 bits/char is just uniform (bias-corrected 4.09); per-character Shannon cannot see input space.
8. **Nonce reuse** - 0 of 13,749 signatures; nonce scan to 2^32 found 0 hits.
9. **Avalanche gaps** - none; 512,000 trials, chi-square 249.8 vs df 255.
10. **22 surviving false statements** in the docs - found by a scanner, fixed with corrections banners and a supersede marker (never deleted). Density: 0.66 per 10k words in both arms, now 0.

## The measurement bugs that looked like stalls

This is the part I find most instructive, because all three looked like infrastructure failures:

- **K normalisation**: `ldexp(1.0, (BITS-1)/2.0)` truncates its exponent. Every 70-bit K was 5.66x too small, which made the engine look superhuman.
- **Entry size**: the DP file stores 65-byte entries with a 30-byte header; we computed progress with 68 bytes, so 27.6% was really 29.0% and 73 DPs/s was really 161.
- **Watchdog false positives**: the engine saves once per minute; our watchdog sampled 20 seconds, declared a stall every ~5 minutes, and restarted a healthy build. Two watchdogs running at once killed each other's engines.

In all three cases the engine was right and the observer was wrong.

## The tools that came out of it

Building the truth checks turned out to be more reusable than the engine:

- **`sahasrara-memory`** - durable notes with revision history, corrections that supersede without deleting, hash-linked checkpoints, and source priority so a stored note is a claim to verify, not authority.
- **`agent-evidence-gate`** - three mechanical levels: L1 presence (an anchor line, DONE items that name real files), L2 relevance (the cited artifact must be from this round, not a ritual repeat), L3 ledger (sha256 at claim time; edits are detected; supersede instead of delete), plus a false-claim scan driven by the project's own correction list.

```
pip install sahasrara-memory
pip install agent-evidence-gate
```

## What is still open

- The DP database is at 58% of a 75% target and building under a scheduled task; the remaining work is time.
- The engine's multi-thread behaviour is deterministic only at one thread; the root causes are documented.
- The hardware wall is real and not a code problem.
- Our own measurement discipline needed a mechanical gate; that gate is now the second package.

## Honest bottom line

The engine works to about 70 bits and hits an information-theoretic wall after that. Every claimed
shortcut we examined turned out to be a bug in how something was measured. The most durable output was
not the solver: it was the habit of pinning every claim to an artifact, and the tools that make that
habit cheap.

---

*Code: [sahasrara-memory](https://github.com/IQ16Elina/sahasrara-memory) (MIT),
[agent-evidence-gate](https://github.com/IQ16Elina/evidence-gate) (MIT).*
