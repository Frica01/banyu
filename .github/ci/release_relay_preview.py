"""V4.2 NON-PRODUCTION reference core. No API, token, dispatcher or signing access.
SQLite here is an isolated test model, NOT a protected GitHub-wide ledger.
"""
import datetime as dt
import hashlib
import json
import re
import sqlite3

REPO = "Frica01/banyu"
FULL_ID = 437829964
FULL_JOBS = frozenset(("test", "visual", "mobile", "journey", "immersive", "android", "apk"))
UTC = dt.timezone.utc

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def parse_request(body, title, now):
    require(isinstance(body, str) and len(body.encode("utf-8")) <= 4096, "body size")
    obj = json.loads(body, object_pairs_hook=unique)
    require(type(obj) is dict, "object required")
    required = {"schemaVersion", "requestId", "repository", "targetBranch",
                "targetSha", "operation", "deploy", "expiresAt"}
    require(required <= obj.keys() <= required | {"androidVersionCode"}, "fields")
    require(type(obj["schemaVersion"]) is int and obj["schemaVersion"] == 1, "schema")
    rid = obj["requestId"]
    require(type(rid) is str and re.fullmatch(r"[a-z0-9][a-z0-9-]{7,63}", rid), "request ID")
    require(title == "[GDS RELEASE REQUEST] " + rid, "title")
    require(obj["repository"] == REPO and obj["targetBranch"] == "main", "target")
    require(type(obj["targetSha"]) is str and re.fullmatch(r"[a-f0-9]{40}", obj["targetSha"]), "SHA")
    require(obj["deploy"] is False, "no deploy")
    require(obj["operation"] in ("full-only", "full-and-android"), "operation")
    if obj["operation"] == "full-and-android":
        v = obj.get("androidVersionCode")
        require(type(v) is int and 1 <= v <= 2100000000, "version")
    else:
        require("androidVersionCode" not in obj, "unexpected version")
    expires = obj["expiresAt"]
    require(type(expires) is str and re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", expires), "expiry format")
    expires = dt.datetime.strptime(expires, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    require(now < expires <= now + dt.timedelta(hours=24), "expired or too far")
    digest = hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()
    return obj, digest

def verify_event(event, *, expected_repo_id, allowed_sender_id):
    """Shape/identity checks for fixture events only; not independent human approval."""
    issue = event.get("issue", {})
    require(event.get("action") == "opened" and issue.get("state") == "open", "event")
    require(event.get("repository", {}).get("id") == expected_repo_id, "repository ID")
    require(event.get("repository", {}).get("full_name") == REPO, "repository name")
    require(event.get("sender", {}).get("id") == allowed_sender_id, "sender")
    require(issue.get("user", {}).get("id") == allowed_sender_id, "issue author")
    require("pull_request" not in issue, "PR input")
    require(type(issue.get("number")) is int and issue["number"] > 0, "issue number")

def dispatch_plan(obj, current_sha, *, protection_verified=False, independent_approval=False,
                  protected_ledger_verified=False):
    # Phase I has no active dispatcher. Never accept payload approval fields or owner role as proof.
    require(obj["operation"] == "full-only", "signing disabled")
    require(obj["targetSha"] == current_sha, "stale target")
    require(protection_verified and independent_approval and protected_ledger_verified, "blocked: trust boundary")
    return {"workflow_id": FULL_ID, "ref": "main", "inputs": {
        "target_sha": obj["targetSha"], "request_id": obj["requestId"]}}

class PreviewLedger:
    """Local transaction model only; never use a runner-local DB as a production ledger."""
    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=10, isolation_level=None)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("CREATE TABLE IF NOT EXISTS requests (id TEXT PRIMARY KEY, digest TEXT NOT NULL, state TEXT NOT NULL)")
    def claim(self, rid, digest):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            old = self.db.execute("SELECT digest,state FROM requests WHERE id=?", (rid,)).fetchone()
            if old:
                require(old[0] == digest, "request ID collision")
                result = (False, old[1])
            else:
                self.db.execute("INSERT INTO requests VALUES (?,?,?)", (rid,digest,"claimed"))
                result = (True, "claimed")
            self.db.commit()
            return result
        except BaseException:
            self.db.rollback()
            raise
    def transition(self, rid, digest, previous, next_state):
        allowed = {("claimed","full_requested"), ("full_requested","full_running"),
                   ("full_requested","dispatch_unknown"), ("full_running","verified"),
                   ("full_running","failed"), ("full_running","cancelled")}
        require((previous,next_state) in allowed, "invalid transition")
        changed = self.db.execute("UPDATE requests SET state=? WHERE id=? AND digest=? AND state=?",
                                  (next_state,rid,digest,previous)).rowcount
        require(changed == 1, "compare-and-swap conflict")
    def close(self):
        self.db.close()

def verify_full_receipt(run, jobs, *, expected_sha, expected_run_id, expected_attempt, expected_repo_id,
                        expected_tree, checkout_trees):
    require(run.get("workflow_id") == FULL_ID and run.get("id") == expected_run_id, "run identity")
    require(run.get("repository", {}).get("id") == expected_repo_id, "run repository")
    require(run.get("head_sha") == expected_sha and run.get("head_branch") == "main", "run target")
    require(run.get("run_attempt") == expected_attempt and run.get("event") == "workflow_dispatch", "run attempt/event")
    require(run.get("status") == "completed" and run.get("conclusion") == "success", "run conclusion")
    require(len(jobs) == len(FULL_JOBS) and {j.get("name") for j in jobs} == FULL_JOBS, "complete original jobs")
    require(all(j.get("status") == "completed" and j.get("conclusion") == "success" for j in jobs), "job result")
    require(set(checkout_trees) == FULL_JOBS and all(t == expected_tree for t in checkout_trees.values()), "checkout tree evidence")
    return True
