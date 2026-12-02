import sys,tempfile,time,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
import main
from activities import handle, migrate, tick
class ActivityTest(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':0,'decor':0,'plants':[],'bridge':0,'pet':0,'furniture':[]});self.p=[{'id':i,'name':str(i),'x':360,'y':255,'look':i} for i in range(2)];self.r={'world':self.w,'players':dict(enumerate(self.p)),'race':None,'activity':None};self.t=100
    def send(self,i,kind,**extra):
        self.t+=.3;return handle(self.r,self.p[i],{'type':kind,**extra},self.t)
    def start(self,k):self.send(0,'activity_start',action=k);self.assertEqual(self.r['activity']['kind'],k)
    def test_kitchen(self):
        self.start('kitchen');self.send(1,'activity_input',value='prep');self.assertEqual(self.r['activity']['step'],0)
        for n in range(5):
            for j,v in enumerate(('prep','cook','serve')):self.send((n+j)%2,'activity_input',value=v)
        self.assertEqual(self.w['coins'],12);self.assertEqual(self.w['materials'],2);self.send(0,'activity_input',value='serve');self.assertEqual(self.w['coins'],12)
    def test_puzzle(self):
        self.start('puzzle');g=self.r['activity']
        for v in g['symbols']:
            self.send(0,'activity_input',value='confirm');self.send(1,'activity_input',value=v);self.send(0,'activity_input',value='confirm')
        self.assertIsNone(self.r['activity']);self.assertEqual(self.w['coins'],12)
    def test_cycling(self):
        self.start('cycling');g=self.r['activity'];self.send(0,'activity_input',value=g['obstacles'][0]);self.assertEqual(g['progress'][0],0)
        for _ in range(20):self.send(0,'activity_input',value=(g['obstacles'][0]+1)%3)
        self.assertEqual(self.w['wins']['cycling'],1)
    def test_ice_and_timeout(self):
        self.start('ice');g=self.r['activity'];self.send(0,'activity_input',value='right');self.assertEqual(g['scores'][0],1);g['scores'][0]=4;g['pos']=[[1,2],[4,4]];g['target']=[2,2];self.send(0,'activity_input',value='right');self.assertEqual(self.w['wins']['ice'],1)
        self.start('ice');tick(self.r,self.t+100);self.assertIsNone(self.r['activity']);self.assertEqual(self.w['coins'],12)
    def test_home_and_explore(self):
        self.p[0].update(x=490,y=410);self.send(0,'explore',action='forest');self.assertEqual(self.w['materials'],1);self.send(0,'explore',action='forest');self.assertEqual(self.w['materials'],1)
        self.p[0].update(x=360,y=255);self.send(0,'interior',item='rug',slot=0);self.assertEqual(len(self.w['interior']),1);self.send(0,'interior_remove',slot=0);self.assertEqual(len(self.w['interior']),0)
        self.send(0,'interaction',action='hand');self.send(1,'interaction',action='hand');self.assertEqual(self.r['bond']['mode'],'hand');self.send(0,'album');self.assertEqual(len(self.w['album']),1)
    def test_websocket(self):
        with tempfile.TemporaryDirectory() as d:
            main.DB=Path(d)/'world.db';main.rooms.clear()
            with TestClient(main.app) as c:
                with c.websocket_connect('/ws/NEW123') as a:
                    a.send_json({'token':'a'*32});a.receive_json();a.receive_json()
                    with c.websocket_connect('/ws/NEW123') as b:
                        b.send_json({'token':'b'*32});b.receive_json();b.receive_json();a.receive_json();a.send_json({'type':'activity_start','action':'puzzle'});x=a.receive_json();y=b.receive_json();self.assertIn('symbols',x['activity']);self.assertNotIn('symbols',y['activity']);v=x['activity']['symbols'][0];b.send_json({'type':'activity_input','value':v});self.assertTrue(a.receive_json()['activity']['pressed'][1]);b.receive_json();a.send_json({'type':'activity_input','value':'confirm'});self.assertEqual(a.receive_json()['activity']['step'],1);self.assertEqual(b.receive_json()['activity']['step'],1)
                    a.receive_json()
if __name__=='__main__':unittest.main()
