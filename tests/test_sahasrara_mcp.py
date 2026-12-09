#!/usr/bin/env python3
"""Protocol, provenance, durability and no-live-state-mutation regressions."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SERVER_PATH = Path(__file__).resolve().parents[1] / "server" / "sahasrara_mcp_server.py"
SEED_PATH = Path(os.environ.get("SAHASRARA_SEED",
    Path(__file__).resolve().parent / "fixtures" / "seed_example.json"))
spec = importlib.util.spec_from_file_location("sahasrara_mcp_server", SERVER_PATH)
server = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(server)


class SahasraraMCPTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="sahasrara-mcp-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.original = (server.HARNESS_ROOT, server.MEMORY_ROOT, server.LOG_FILE,
                         server.CHECKPOINT_FILE, server.ARCHIVE_FILE,
                         server.LEGACY_STATE_FILE, server.DESKTOP_PROFILE_FILE,
                         server.STATUS_REPORT_FILE)
        server.HARNESS_ROOT = self.root
        server.MEMORY_ROOT = self.root / "memory"
        server.LOG_FILE = server.MEMORY_ROOT / "memory_events.jsonl"
        server.CHECKPOINT_FILE = server.MEMORY_ROOT / "verified_checkpoints.jsonl"
        server.ARCHIVE_FILE = SEED_PATH
        server.LEGACY_STATE_FILE = self.root / "SAHASRARA_AI_STATE.json"
        server.DESKTOP_PROFILE_FILE = self.root / "desktop_profile.json"
        server.STATUS_REPORT_FILE = self.root / "INTEGRATION_STATUS.md"
        server.LEGACY_STATE_FILE.write_text(json.dumps({"dharma":"Bitcoin puzzle #71"}), encoding="utf8")
        self.addCleanup(self.restore)

    def restore(self):
        (server.HARNESS_ROOT, server.MEMORY_ROOT, server.LOG_FILE,
         server.CHECKPOINT_FILE, server.ARCHIVE_FILE, server.LEGACY_STATE_FILE,
         server.DESKTOP_PROFILE_FILE, server.STATUS_REPORT_FILE) = self.original

    @unittest.skipUnless(os.environ.get("SAHASRARA_SEED"), "requires a full archive (set SAHASRARA_SEED)")
    def test_actual_archive_sources_and_temporal_slots(self):
        fixture = json.loads(Path(SEED_PATH).read_text(encoding="utf8"))
        rows = server._archive()
        self.assertEqual(len(rows), len(fixture))
        self.assertEqual(sum(r["role"] == "user" for r in rows),
                         sum(r["role"] == "user" for r in fixture))
        self.assertEqual(rows[-1]["role"], fixture[-1]["role"])

    def test_saved_dharma_read_only_lower_authority(self):
        digest = hashlib.sha256(server.LEGACY_STATE_FILE.read_bytes()).hexdigest()
        status = server._tool("memory_status", {})
        context = server._tool("memory_context", {"query":"latest project instruction"})
        self.assertEqual(status["legacy_saved_dharma"], "Bitcoin puzzle #71")
        self.assertIn("Latest direct user", context["next_action_policy"])
        self.assertEqual(digest, hashlib.sha256(server.LEGACY_STATE_FILE.read_bytes()).hexdigest())
        self.assertFalse(server.LOG_FILE.exists())

    @unittest.skipUnless(os.environ.get("SAHASRARA_SEED"), "requires a full archive (set SAHASRARA_SEED)")
    def test_context_is_usable_when_small_model_omits_optional_query(self):
        context = server._tool("memory_context", {})
        facts = context["priority_facts"]
        self.assertEqual(facts["persisted_Harness_state_dharma_NOT_a_current_user_request"], "Bitcoin puzzle #71")
        self.assertIn("final engine", facts["archived_explicit_user_final_engine_goal"])
        self.assertIn("report", facts["archived_earlier_user_plan"])

    def test_archive_filtering_with_example_seed(self):
        rows = server._archive()
        self.assertTrue(all(r["role"] in ("user","tool_result") for r in rows))
        seqs = [r["archive_seq"] for r in rows]
        self.assertEqual(seqs, sorted(seqs))
        self.assertTrue(len(rows) >= 1)

    def test_write_recall_correct_revisions(self):
        first = server._tool("memory_remember", {"kind":"decision", "key":"database", "value":"SQLite"})["event"]
        second = server._tool("memory_correct", {"key":"database", "value":"PostgreSQL"})["event"]
        self.assertEqual(second["supersedes"], first["id"])
        recalled = server._tool("memory_recall", {"key":"database"})
        self.assertTrue(recalled["found"])
        self.assertEqual(recalled["latest"]["value"], "PostgreSQL")
        self.assertEqual(recalled["previous_revision"]["value"], "SQLite")
        self.assertEqual(recalled["revision_count"], 2)
        self.assertEqual(len(server._tool("memory_timeline", {"key":"database"})["events"]), 2)
        self.assertEqual(len(server._notes()), 2)
        self.assertEqual(first["origin"], "mcp_tool_call_unverified")

    def test_reject_missing_key_or_unsafe_arguments(self):
        with self.assertRaises(ValueError):
            server._tool("memory_correct", {"key":"absent", "value":"x"})
        with self.assertRaises(ValueError):
            server._tool("memory_remember", {"kind":"fact", "key":"bad\nkey", "value":"x"})
        with self.assertRaises(ValueError):
            server._tool("memory_search", {"query":"project", "limit":999})
        self.assertFalse(server.LOG_FILE.exists())

    @unittest.skipUnless(os.environ.get("SAHASRARA_SEED"), "requires a full archive (set SAHASRARA_SEED)")
    def test_search_source_provenance(self):
        hits = server._tool("memory_search", {"query":"final engine", "limit":10})["hits"]
        self.assertTrue(any(x.get("source_seq") == 2946 and x["source_role"] == "user" for x in hits))
        status = server._tool("memory_status", {})
        self.assertEqual(status["archive_tool_reports"], 1)

    def test_protocol_handshake_and_tool_exposure(self):
        init = server._reply({"jsonrpc":"2.0", "id":1, "method":"initialize",
                              "params":{"protocolVersion":"2026-07-28", "capabilities":{}}})
        self.assertEqual(init["result"]["protocolVersion"], "2026-07-28")
        self.assertIn("instructions", init["result"])
        tools = server._reply({"jsonrpc":"2.0", "id":2, "method":"tools/list"})["result"]["tools"]
        self.assertEqual(len(tools), 9)
        status = server._reply({"jsonrpc":"2.0", "id":3, "method":"tools/call",
                                "params":{"name":"memory_status", "arguments":{}}})
        self.assertEqual(json.loads(status["result"]["content"][0]["text"])["status"], "ok")
        self.assertIsNone(server._reply({"jsonrpc":"2.0", "method":"notifications/initialized"}))

    def test_live_profile_supersedes_stale_install_report(self):
        server.DESKTOP_PROFILE_FILE.write_text(json.dumps({
            "dependencies": {"@local/sahasrara-memory": "link:C:/workspace/sahasrara_dsh_plugin"},
            "dsh": {"profile": {"bundles": ["@local/sahasrara-memory"]}}
        }), encoding="utf8")
        server.STATUS_REPORT_FILE.write_text(
            "Status: prepared and tested, awaiting native Plugin Manager activation.",
            encoding="utf8")
        r = server._tool("memory_reconcile", {})
        self.assertTrue(r["desktop_plugin"]["verified"])
        self.assertEqual(r["desktop_plugin"]["status"], "enabled_in_desktop_profile")
        self.assertEqual(r["conflicts"][0]["resolution"],
                         "old_report_superseded_by_live_desktop_profile")
        self.assertEqual(server._tool("memory_context", {})[
            "current_state_reconciliation"]["desktop_plugin"]["status"],
            "enabled_in_desktop_profile")
        self.assertTrue(server._tool("memory_status", {})["desktop_plugin"]["verified"])
        server.STATUS_REPORT_FILE.write_text(
            'Native plugin activated and verified. Old report said "awaiting native Plugin Manager activation".',
            encoding="utf8")
        self.assertEqual(server._tool("memory_reconcile", {})["conflicts"], [])

    def test_reconcile_unknown_profile_and_correction_history(self):
        server.STATUS_REPORT_FILE.write_text(
            "awaiting native Plugin Manager activation", encoding="utf8")
        unknown = server._tool("memory_reconcile", {})
        self.assertFalse(unknown["desktop_plugin"]["verified"])
        self.assertEqual(unknown["desktop_plugin"]["status"], "profile_unavailable")
        self.assertEqual(unknown["conflicts"], [])
        old = server._tool("memory_remember", {
            "key": "desktop_memory_test_01", "value": "before", "kind": "fact"})["event"]
        updated = server._tool("memory_correct", {
            "key": "desktop_memory_test_01", "value": "after"})["event"]
        result = server._tool("memory_reconcile", {"key": "desktop_memory_test_01"})
        detail = result["selected_key"]
        self.assertEqual(detail["latest"]["value"], "after")
        self.assertEqual(detail["previous_revision"]["value"], "before")
        self.assertEqual(detail["latest"]["supersedes"], old["id"])
        self.assertTrue(detail["previous_event_superseded"])
        self.assertIn("desktop_memory_test_01", result["keys_with_corrections"])
        hits = server._tool("memory_search", {"query": "desktop memory test", "limit": 10})["hits"]
        self.assertTrue(any(h.get("id") == updated["id"] for h in hits))
        with self.assertRaises(ValueError):
            server._tool("memory_reconcile", {"key": ""})

    def test_auto_checkpoint_deduplicates_repeated_observations(self):
        server.DESKTOP_PROFILE_FILE.write_text(json.dumps({
            "dependencies": {"@local/sahasrara-memory": "link:C:/workspace/sahasrara_dsh_plugin"},
            "dsh": {"profile": {"bundles": ["@local/sahasrara-memory"]}}
        }), encoding="utf8")
        first = server._tool("memory_status", {})["latest_auto_checkpoint"]
        second = server._tool("memory_context", {})[
            "current_state_reconciliation"]["latest_auto_checkpoint"]
        self.assertTrue(first["new_event_recorded"])
        self.assertFalse(second["new_event_recorded"])
        self.assertEqual(first["id"], second["id"])
        self.assertEqual(len(server._checkpoints()), 1)
        rows = server._tool("memory_checkpoints", {"limit": 20})
        self.assertEqual(rows["total_matching"], 1)
        self.assertEqual(rows["events"][0]["evidence_scope"],
                         "live_desktop_profile_configuration_only")
        self.assertTrue(rows["events"][0]["verified"])
        self.assertFalse(server.LOG_FILE.exists())

    def test_checkpoint_state_transitions_and_integrity(self):
        unknown = server._tool("memory_reconcile", {})["latest_auto_checkpoint"]
        self.assertFalse(unknown["verified"])
        self.assertEqual(len(server._checkpoints()), 1)
        server.DESKTOP_PROFILE_FILE.write_text(json.dumps({
            "dependencies": {"@local/sahasrara-memory": "link:C:/workspace/sahasrara_dsh_plugin"},
            "dsh": {"profile": {"bundles": ["@local/sahasrara-memory"]}}
        }), encoding="utf8")
        active = server._tool("memory_reconcile", {})["latest_auto_checkpoint"]
        self.assertTrue(active["verified"])
        self.assertNotEqual(active["id"], unknown["id"])
        rows = server._tool("memory_checkpoints", {"subject":"desktop_plugin_profile"})["events"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1]["supersedes"], rows[0]["id"])
        self.assertEqual(rows[1]["previous_hash"], rows[0]["entry_hash"])
        self.assertEqual(server._checkpoints(), rows)
        server.DESKTOP_PROFILE_FILE.write_text(json.dumps({
            "dependencies": {"@local/sahasrara-memory": "link:C:/workspace/sahasrara_dsh_plugin"},
            "dsh": {"profile": {"bundles": []}}
        }), encoding="utf8")
        disabled = server._tool("memory_reconcile", {})["latest_auto_checkpoint"]
        self.assertFalse(disabled["verified"])
        self.assertEqual(len(server._checkpoints()), 3)

    def test_note_correction_checkpoint_verifies_link_only(self):
        first = server._tool("memory_remember", {
            "key": "release_state", "value": "draft", "kind": "status"})["event"]
        result = server._tool("memory_correct", {
            "key": "release_state", "value": "complete"})
        checkpoint = result["latest_auto_checkpoint"]
        self.assertTrue(checkpoint["verified"])
        self.assertTrue(checkpoint["new_event_recorded"])
        self.assertEqual(result["event"]["supersedes"], first["id"])
        chain = server._tool("memory_reconcile", {"key": "release_state"})
        self.assertEqual(chain["selected_key"]["latest_auto_checkpoint"]["id"],
                         checkpoint["id"])
        self.assertFalse(chain["selected_key"]["latest_auto_checkpoint"]["new_event_recorded"])
        rows = server._tool("memory_checkpoints", {"subject":"note_revision:release_state"})["events"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["evidence_scope"], "event_linkage_not_fact_truth")
        self.assertTrue(rows[0]["observation"]["correction_link_valid"])

    def test_checkpoint_tamper_is_detected_without_further_writes(self):
        server._tool("memory_reconcile", {})
        original = server.CHECKPOINT_FILE.read_text(encoding="utf8")
        server.CHECKPOINT_FILE.write_text(original.replace(
            "desktop_plugin_profile", "not_the_same_profile", 1), encoding="utf8")
        result = server._tool("memory_reconcile", {})
        self.assertEqual(result["latest_auto_checkpoint"]["checkpoint_status"], "error")
        self.assertTrue(result["mcp_server_responding_now"])
        with self.assertRaisesRegex(ValueError, "integrity chain"):
            server._tool("memory_checkpoints", {})
        self.assertEqual(server.CHECKPOINT_FILE.read_text(encoding="utf8"),
                         original.replace("desktop_plugin_profile", "not_the_same_profile", 1))

    def test_correction_saved_even_when_audit_journal_damaged(self):
        server._tool("memory_reconcile", {})
        broken = server.CHECKPOINT_FILE.read_text(encoding="utf8").replace(
            "desktop_plugin_profile", "tampered_profile", 1)
        server.CHECKPOINT_FILE.write_text(broken, encoding="utf8")
        server._tool("memory_remember", {
            "key": "verified_fix", "value": "draft", "kind": "fact"})
        result = server._tool("memory_correct", {
            "key": "verified_fix", "value": "final"})
        self.assertTrue(result["saved"])
        self.assertEqual(result["latest_auto_checkpoint"]["checkpoint_status"], "error")
        self.assertEqual(server._tool("memory_recall", {
            "key": "verified_fix"})["latest"]["value"], "final")
        self.assertEqual(len(server._notes()), 2)
        self.assertEqual(server.CHECKPOINT_FILE.read_text(encoding="utf8"), broken)

    def test_subprocess_restart_persistence(self):
        env = {**os.environ, "SAHASRARA_HARNESS_ROOT":str(self.root),
               "SAHASRARA_MEMORY_DIR":str(self.root/"memory"),
               "SAHASRARA_ARCHIVE_PATH":str(SEED_PATH)}
        def run_one(name: str, args: dict) -> dict:
            calls = [json.dumps({"jsonrpc":"2.0", "id":1, "method":"initialize",
                                 "params":{"protocolVersion":"2025-11-25", "capabilities":{}}}),
                     json.dumps({"jsonrpc":"2.0", "method":"notifications/initialized"}),
                     json.dumps({"jsonrpc":"2.0", "id":2, "method":"tools/call",
                                 "params":{"name":name, "arguments":args}})]
            p = subprocess.run([sys.executable, str(SERVER_PATH)],
                               input="\n".join(calls)+"\n", text=True,
                               capture_output=True, env=env, timeout=12, check=True)
            self.assertEqual(p.stderr, "")
            lines = [json.loads(x) for x in p.stdout.splitlines()]
            self.assertEqual(len(lines), 2)
            return json.loads(lines[-1]["result"]["content"][0]["text"])
        run_one("memory_remember", {"key":"canary", "value":"saffron-527", "kind":"fact"})
        self.assertEqual(run_one("memory_recall", {"key":"canary"})["latest"]["value"], "saffron-527")

    def test_concurrent_checkpoint_writers_deduplicate(self):
        server.DESKTOP_PROFILE_FILE.write_text(json.dumps({
            "dependencies": {"@local/sahasrara-memory": "link:C:/workspace/sahasrara_dsh_plugin"},
            "dsh": {"profile": {"bundles": ["@local/sahasrara-memory"]}}
        }), encoding="utf8")
        env = {**os.environ, "SAHASRARA_HARNESS_ROOT": str(self.root),
               "SAHASRARA_MEMORY_DIR": str(self.root / "memory"),
               "SAHASRARA_ARCHIVE_PATH": str(SEED_PATH),
               "SAHASRARA_DESKTOP_PROFILE": str(server.DESKTOP_PROFILE_FILE),
               "SAHASRARA_STATUS_REPORT": str(server.STATUS_REPORT_FILE)}
        request = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                              "params": {"name": "memory_reconcile", "arguments": {}}})
        processes = [subprocess.Popen([sys.executable, str(SERVER_PATH)],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, text=True, env=env)
                     for _ in range(4)]
        checkpoint_ids = []
        for p in processes:
            stdout, stderr = p.communicate(request + "\n", timeout=12)
            self.assertEqual(p.returncode, 0)
            self.assertEqual(stderr, "")
            response = json.loads(json.loads(stdout)["result"]["content"][0]["text"])
            checkpoint_ids.append(response["latest_auto_checkpoint"]["id"])
        self.assertEqual(len(set(checkpoint_ids)), 1)
        self.assertEqual(len(server._checkpoints()), 1)

    def test_checkpoint_persists_across_server_process_restart(self):
        server.DESKTOP_PROFILE_FILE.write_text(json.dumps({
            "dependencies": {"@local/sahasrara-memory": "link:C:/workspace/sahasrara_dsh_plugin"},
            "dsh": {"profile": {"bundles": ["@local/sahasrara-memory"]}}
        }), encoding="utf8")
        env = {**os.environ, "SAHASRARA_HARNESS_ROOT": str(self.root),
               "SAHASRARA_MEMORY_DIR": str(self.root / "memory"),
               "SAHASRARA_ARCHIVE_PATH": str(SEED_PATH),
               "SAHASRARA_DESKTOP_PROFILE": str(server.DESKTOP_PROFILE_FILE),
               "SAHASRARA_STATUS_REPORT": str(server.STATUS_REPORT_FILE)}

        def run_tool(name, args):
            request = json.dumps({"jsonrpc": "2.0", "id": 1,
                                  "method": "tools/call",
                                  "params": {"name": name, "arguments": args}})
            run = subprocess.run([sys.executable, str(SERVER_PATH)],
                                 input=request + "\n", text=True, capture_output=True,
                                 env=env, timeout=12, check=True)
            self.assertEqual(run.stderr, "")
            return json.loads(json.loads(run.stdout)["result"]["content"][0]["text"])

        first = run_tool("memory_reconcile", {})["latest_auto_checkpoint"]
        second = run_tool("memory_reconcile", {})["latest_auto_checkpoint"]
        self.assertTrue(first["new_event_recorded"])
        self.assertFalse(second["new_event_recorded"])
        self.assertEqual(first["id"], second["id"])
        replay = run_tool("memory_checkpoints", {})
        self.assertEqual(replay["total_matching"], 1)
        self.assertEqual(replay["events"][0]["id"], first["id"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
