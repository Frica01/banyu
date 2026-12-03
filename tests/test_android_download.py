"""Official Android APK download routes: real release bytes, headers and restricted fallback."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
import main


class AndroidDownloadTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app, follow_redirects=False)

    def tearDown(self):
        self.client.close()

    def test_real_published_bundle(self):
        meta = self.client.get('/downloads/android-update.json')
        self.assertEqual(meta.status_code, 200)
        self.assertTrue(meta.headers['content-type'].startswith('application/json'))
        manifest = meta.json()
        self.assertEqual(manifest['packageName'], 'com.frica.banyu.android')
        self.assertGreaterEqual(manifest['versionCode'], 1)
        apk = self.client.get('/downloads/BANYU.apk')
        self.assertEqual(apk.status_code, 200)
        self.assertEqual(apk.headers['content-type'], 'application/vnd.android.package-archive')
        self.assertIn('attachment', apk.headers['content-disposition'])
        self.assertIn('BANYU.apk', apk.headers['content-disposition'])
        self.assertEqual(apk.headers['cache-control'], 'no-store')
        self.assertEqual(apk.headers['x-content-type-options'], 'nosniff')
        self.assertEqual(len(apk.content), manifest['size'])
        digest = hashlib.sha256(apk.content).hexdigest()
        self.assertEqual(digest, manifest['sha256'])
        check = self.client.get('/downloads/BANYU-SHA256.txt')
        self.assertEqual(check.status_code, 200)
        self.assertEqual(check.text.split(), [digest, 'BANYU.apk'])
        head = self.client.head('/downloads/BANYU.apk')
        self.assertEqual(head.status_code, 200)
        self.assertEqual(int(head.headers['content-length']), manifest['size'])
        self.assertEqual(head.content, b'')

    def test_other_files_are_not_public(self):
        for name in ('README.md', 'private.p12', 'BANYU-test.apk', 'BANYU-unsigned.apk'):
            self.assertEqual(self.client.get('/downloads/'+name).status_code, 404)

    def test_missing_or_incomplete_bundle_has_fixed_https_fallback(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(main, 'ROOT', Path(tmp)):
            directory = Path(tmp)/'downloads'
            directory.mkdir()
            (directory/'BANYU.apk').write_bytes(b'incomplete release')
            for name in ('BANYU.apk','BANYU-SHA256.txt','android-update.json'):
                for method in ('GET','HEAD'):
                    res = self.client.request(method, '/downloads/'+name)
                    self.assertEqual(res.status_code, 307)
                    self.assertEqual(res.headers['location'],
                        'https://raw.githubusercontent.com/Frica01/banyu/main/downloads/'+name)
                    self.assertEqual(res.headers['cache-control'], 'no-store')
