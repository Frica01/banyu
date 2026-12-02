import asyncio, sqlite3, tempfile, unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
import backup, main

class Stability45(unittest.TestCase):
    def test_restore_land_position(self):
        r={'world':{},'resume45':{}};p={'id':0,'scene':'forest','x':490,'y':410}
        main.remember_position(r,p);new={'id':0,'scene':'home','x':330,'y':310};main.restore_position(r,new,100)
        self.assertEqual((new['scene'],new['x'],new['y']),('forest',490,410));self.assertEqual(new['portal_at'],101.2)
    def test_restore_rejects_blocked_furniture(self):
        r={'world':{'interior':[{'item':'sofa','slot':0}]},'resume45':{0:('interior',420,270)}}
        p={'id':0,'scene':'home','x':330,'y':310};main.restore_position(r,p,100);self.assertEqual(p['scene'],'home')
    def test_never_resume_transient_scenes(self):
        for scene in ('sea','island','park'):
            r={'world':{},'resume45':{0:('home',330,310)}};main.remember_position(r,{'id':0,'scene':scene,'x':500,'y':400});self.assertNotIn(0,r['resume45'])
    def test_combat_not_resumed_as_land(self):
        r={'world':{},'combat':{},'resume45':{0:('home',330,310)}};r['combat']={'phase':'playing'};main.remember_position(r,{'id':0,'scene':'home','x':500,'y':400});self.assertNotIn(0,r['resume45'])
    def test_backup_snapshot_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'world.db';dst=Path(d)/'snap.db'
            with closing(sqlite3.connect(src)) as conn:
                conn.execute('PRAGMA journal_mode=WAL');conn.execute('CREATE TABLE worlds(code TEXT,state TEXT)');conn.execute('INSERT INTO worlds VALUES (?,?)',('ABC123','old'));conn.commit()
                backup.backup(src,dst);conn.execute('UPDATE worlds SET state=?',('new',));conn.commit()
                with closing(sqlite3.connect(dst)) as snap:self.assertEqual(snap.execute('SELECT state FROM worlds').fetchone(),('old',));self.assertEqual(snap.execute('PRAGMA integrity_check').fetchone(),('ok',))
                with self.assertRaises(FileExistsError):backup.backup(src,dst)
                with self.assertRaises(FileNotFoundError):backup.backup(Path(d)/'missing.db',Path(d)/'other.db')
    def test_slow_socket_does_not_block_partner_delivery(self):
        class Socket:
            def __init__(self,delay):self.delay=delay;self.delivered=False
            async def send_json(self,data):await asyncio.sleep(self.delay);self.delivered=True
        async def run():
            slow,fast=Socket(2),Socket(0);r={'sockets':{'a':slow,'b':fast},'players':{'a':{'id':0},'b':{'id':1}}}
            with patch.object(main,'state',return_value={}):
                task=asyncio.create_task(main.broadcast(r));await asyncio.sleep(.05);self.assertTrue(fast.delivered);self.assertFalse(task.done());await asyncio.wait_for(task,.6);self.assertFalse(slow.delivered)
        asyncio.run(run())
