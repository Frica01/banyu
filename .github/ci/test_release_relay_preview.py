import concurrent.futures
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from release_relay_preview import *

SHA = "a" * 40
NOW = dt.datetime(2026, 12, 4, 0, tzinfo=UTC)
TITLE = "[GDS RELEASE REQUEST] banyu-full-preview"
BASE = dict(schemaVersion=1, requestId="banyu-full-preview", repository=REPO,
            targetBranch="main", targetSha=SHA, operation="full-only",
            deploy=False, expiresAt="2026-12-04T01:00:00Z")
def parse(obj=BASE):
    return parse_request(json.dumps(obj), TITLE, NOW)

class Preview(unittest.TestCase):
    def test_strict_request_and_canonical_digest(self):
        obj, digest = parse()
        self.assertEqual(digest, parse(dict(reversed(list(BASE.items()))))[1])
        self.assertEqual(obj, BASE)
        for change in [{"approved": True}, {"deploy": True}, {"deploy": 0},
                       {"schemaVersion": True}, {"repository": "other/repo"},
                       {"targetBranch": "dev"}, {"targetSha": "main"},
                       {"operation": "shell"}, {"expiresAt": "2026-12-03T01:00:00Z"},
                       {"expiresAt": "2026-12-06T01:00:00Z"}, {"androidVersionCode": 2}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                parse({**BASE, **change})
        with self.assertRaises(ValueError):
            parse_request(json.dumps(BASE)[:-1]+',"deploy":false}', TITLE, NOW)
        with self.assertRaises(ValueError):
            parse_request(json.dumps(BASE), TITLE+"x", NOW)
        self.assertEqual(parse({**BASE, "operation":"full-and-android", "androidVersionCode":2})[0]["androidVersionCode"],2)
        for v in (None, True, 0, -1, 2.1, 2100000001):
            with self.assertRaises(ValueError):
                parse({**BASE, "operation":"full-and-android", "androidVersionCode":v})
    def test_event_is_not_approval(self):
        event = {"action":"opened","repository":{"id":7,"full_name":REPO},
                 "sender":{"id":9},"issue":{"number":1,"state":"open","user":{"id":9}}}
        verify_event(event, expected_repo_id=7, allowed_sender_id=9)
        for update in ({"action":"edited"},{"sender":{"id":10}},{"repository":{"id":8,"full_name":REPO}}):
            with self.assertRaises(ValueError):
                verify_event({**event,**update},expected_repo_id=7,allowed_sender_id=9)
        with self.assertRaises(ValueError):
            dispatch_plan(BASE,SHA)
        with self.assertRaises(ValueError):
            dispatch_plan(BASE,SHA,protection_verified=True,independent_approval=True)
        flags = dict(protection_verified=True, independent_approval=True, protected_ledger_verified=True)
        self.assertEqual(dispatch_plan(BASE,SHA,**flags)["workflow_id"],FULL_ID)
        with self.assertRaises(ValueError):
            dispatch_plan(BASE,"b"*40,**flags)
        with self.assertRaises(ValueError):
            dispatch_plan({**BASE,"operation":"full-and-android","androidVersionCode":2},SHA,**flags)
    def test_atomic_claim_and_recovery(self):
        _, digest = parse()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"preview.sqlite"
            first = PreviewLedger(path)
            def claim(_):
                ledger = PreviewLedger(path)
                try: return ledger.claim(BASE["requestId"],digest)
                finally: ledger.close()
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                self.assertEqual(sum(new for new,_ in pool.map(claim,range(8))),1)
            rid = BASE["requestId"]
            first.transition(rid,digest,"claimed","full_requested")
            first.transition(rid,digest,"full_requested","dispatch_unknown")
            first.close()
            reopened = PreviewLedger(path)
            try:
                self.assertEqual(reopened.claim(rid,digest),(False,"dispatch_unknown"))
                with self.assertRaises(ValueError): reopened.claim(rid,"b"*64)
                with self.assertRaises(ValueError): reopened.transition(rid,digest,"claimed","full_requested")
                with self.assertRaises(ValueError): reopened.transition(rid,digest,"dispatch_unknown","full_requested")
            finally: reopened.close()
    def test_receipt_rejects_incomplete_or_wrong_run(self):
        run = dict(workflow_id=FULL_ID,id=23,repository={"id":7},head_sha=SHA,
                   head_branch="main",run_attempt=2,event="workflow_dispatch",
                   status="completed",conclusion="success")
        jobs = [dict(name=n,status="completed",conclusion="success") for n in FULL_JOBS]
        trees = {n:"b"*40 for n in FULL_JOBS}
        args = dict(expected_sha=SHA,expected_run_id=23,expected_attempt=2,expected_repo_id=7,
                    expected_tree="b"*40,checkout_trees=trees)
        self.assertTrue(verify_full_receipt(run,jobs,**args))
        for change in [{"event":"push"},{"workflow_id":1},{"head_sha":"c"*40},{"run_attempt":1},
                       {"conclusion":"cancelled"},{"conclusion":"failure"}]:
            with self.assertRaises(ValueError): verify_full_receipt({**run,**change},jobs,**args)
        for subset in (jobs[:-1],[{**jobs[0],"conclusion":"skipped"},*jobs[1:]]):
            with self.assertRaises(ValueError): verify_full_receipt(run,subset,**args)
        with self.assertRaises(ValueError):
            verify_full_receipt(run,jobs,**{**args,"checkout_trees":{}})

if __name__ == "__main__":
    unittest.main()
