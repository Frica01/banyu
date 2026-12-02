import json, sqlite3, tempfile, unittest
from pathlib import Path
from contextlib import closing
from unittest.mock import patch, Mock
from fastapi.testclient import TestClient
import deploy, main

class Release49(unittest.TestCase):
    def test_first_start_creates_schema_and_health(self):
        with tempfile.TemporaryDirectory() as d, patch.object(main,'DB',Path(d)/'world.db'):
            with TestClient(main.app) as client:
                self.assertEqual(client.get('/healthz').json(),{'status':'ok'})
                self.assertEqual(main.load('ABC123')['coins'],0)
                main.DB.unlink()
                self.assertEqual(client.get('/healthz').status_code,503)
                self.assertFalse(main.DB.exists())
    def test_health_checks_real_schema(self):
        with tempfile.TemporaryDirectory() as d, patch.object(main,'DB',Path(d)/'world.db'):
            with TestClient(main.app) as client:
                with closing(sqlite3.connect(main.DB)) as db, db:db.execute('DROP TABLE worlds')
                self.assertEqual(client.get('/healthz').status_code,503)
    def test_health_checks_simulation_task(self):
        with tempfile.TemporaryDirectory() as d, patch.object(main,'DB',Path(d)/'world.db'):
            with TestClient(main.app) as client:
                task=main.app.state.simulation_task
                try:
                    main.app.state.simulation_task=Mock(done=Mock(return_value=True))
                    self.assertEqual(client.get('/healthz').status_code,503)
                finally:main.app.state.simulation_task=task
    def test_source_selection(self):
        self.assertIsNone(deploy.select_source([],set()))
        self.assertEqual(deploy.select_source([('a','banyu-data',True)],{'banyu-data'}),'banyu-data')
        self.assertEqual(deploy.select_source([],{'banyu_old_world'}),'banyu_old_world')
        with self.assertRaises(RuntimeError):deploy.select_source([('a','banyu-data',True)],{'banyu-data','banyu_old_world'},'banyu_old_world')
        with self.assertRaises(RuntimeError):deploy.select_source([('a','banyu-data',True),('b','banyu_old_world',False)],{'banyu-data','banyu_old_world'})
        with self.assertRaises(RuntimeError):deploy.select_source([],{'banyu-data','banyu_old_world'},'banyu_old_world')
    def test_verify_backup(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);self.assertEqual(deploy.verify_backup(folder),0)
            with self.assertRaises(RuntimeError):deploy.verify_backup(folder,True)
            with closing(sqlite3.connect(folder/'world.db')) as db, db:
                db.execute('CREATE TABLE worlds(code TEXT,state TEXT)');db.execute('INSERT INTO worlds VALUES (?,?)',('ABC123',json.dumps({'coins':42})))
            self.assertEqual(deploy.verify_backup(folder,True),1)
            with closing(sqlite3.connect(folder/'world.db')) as db, db:db.execute("UPDATE worlds SET state='null'")
            with self.assertRaises(RuntimeError):deploy.verify_backup(folder,True)
    def test_corrupt_backup_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/'world.db').write_bytes(b'not a database'*40)
            with self.assertRaises(sqlite3.DatabaseError):deploy.verify_backup(d,True)
    def test_backup_failure_restarts_old_container_before_removal(self):
        # Simulate a recognized old container and a failed backup verification.
        import os
        info=[{'Config':{'Labels':{'com.docker.compose.service':'game','com.docker.compose.project':'banyu'}},'Mounts':[{'Destination':'/data','Type':'volume','Name':'banyu-data'}],'State':{'Running':True}}]
        responses={('ps','-q','--filter','publish=8000'):'old',('ps','-aq','--filter','name=^/banyu-game$'):'old',('inspect','old'):json.dumps(info),('volume','ls','-q'):'banyu-data'}
        with tempfile.TemporaryDirectory() as d, patch.object(deploy,'out',side_effect=lambda *a:responses[a]), patch.object(deploy,'run') as run, patch.object(deploy,'verify_backup',side_effect=RuntimeError('corrupt')), patch.object(deploy.sp,'run') as restart, patch.object(deploy.os,'chdir'), patch.object(deploy.pathlib.Path,'mkdir'), patch.dict(os.environ,{'BANYU_OLD_VOLUME':''}):
            with self.assertRaisesRegex(RuntimeError,'corrupt'):deploy.main()
            self.assertIn(('stop','old'),[c.args for c in run.call_args_list])
            self.assertFalse(any(c.args[:1]==('rm',) or c.args[:2]==('compose','up') for c in run.call_args_list))
            restart.assert_called_once_with(['docker','start','old'])
