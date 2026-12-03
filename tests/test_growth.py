import json, sqlite3, tempfile, unittest, sys
from contextlib import closing
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
import main
class GrowthTest(unittest.TestCase):
    def test_migration_and_furniture(self):
        with tempfile.TemporaryDirectory() as d:
            main.DB=Path(d)/'world.db';main.rooms.clear()
            old={'coins':15,'plants':[],'decor':1,'bridge':0,'pet':2,'owners':{'a'*32:0},'events':[]}
            with closing(sqlite3.connect(main.DB)) as db, db:
                db.execute('CREATE TABLE worlds (code TEXT PRIMARY KEY,state TEXT NOT NULL)');db.execute('INSERT INTO worlds VALUES (?,?)',('GROWTH',json.dumps(old)))
            with TestClient(main.app) as c:
                with c.websocket_connect('/ws/GROWTH') as a:
                    a.send_json({'token':'a'*32});a.receive_json();s=a.receive_json();self.assertEqual(s['world']['coins'],15);self.assertEqual(s['world']['furniture'],[])
                    with c.websocket_connect('/ws/GROWTH') as b:
                        b.send_json({'token':'b'*32});b.receive_json();b.receive_json();a.receive_json()
                        r=main.rooms['GROWTH'];p=r['players']['a'*32]
                        a.send_json({'type':'decorate','item':'bench','x':300,'y':300});s=a.receive_json();self.assertEqual(s['world']['coins'],10);self.assertEqual(b.receive_json()['world']['furniture'][0]['item'],'bench')
                        for x,y,item in [(300,300,'lamp'),(0,0,'bench'),(340,300,'invalid')]:
                            p['cool']=0;a.send_json({'type':'decorate','item':item,'x':x,'y':y});self.assertEqual(a.receive_json()['world']['coins'],10);b.receive_json()
                        p['cool']=0;a.send_json({'type':'remove_decor','index':0});self.assertEqual(a.receive_json()['world']['coins'],15);self.assertEqual(b.receive_json()['world']['furniture'],[])
                        a.send_json({'type':'look'});a.receive_json();b.receive_json();self.assertEqual(main.load('GROWTH')['profiles']['0'],1)
                        self.assertEqual(main.load('GROWTH')['pet'],2)
                    a.receive_json()
                main.rooms.clear()
                with c.websocket_connect('/ws/GROWTH') as a:
                    a.send_json({'token':'a'*32});a.receive_json();self.assertEqual(a.receive_json()['players'][0]['look'],1)
    def test_collision(self):
        w={'bridge':0};self.assertFalse(main.walkable(600,340,w));self.assertFalse(main.walkable(360,180,w));self.assertFalse(main.walkable(900,480,w));self.assertTrue(main.walkable(175,145,w));self.assertFalse(main.walkable(35,40,w));self.assertTrue(main.walkable(330,310,w));w['bridge']=1;self.assertTrue(main.walkable(600,340,w))
if __name__=='__main__': unittest.main()
