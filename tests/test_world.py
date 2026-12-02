import os, tempfile, time, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
import main
class WorldTest(unittest.TestCase):
    def test_cooperation(self):
        with tempfile.TemporaryDirectory() as d:
            main.DB=Path(d)/'world.db';main.rooms.clear()
            with TestClient(main.app) as client:
                self.assertEqual(client.get('/').status_code,200)
                with client.websocket_connect('/ws/TEST88') as a:
                    a.send_json({'token':'a'*32,'name':'A'});self.assertEqual(a.receive_json()['id'],0);a.receive_json()
                    with client.websocket_connect('/ws/TEST88') as b:
                        b.send_json({'token':'b'*32,'name':'B'});self.assertEqual(b.receive_json()['id'],1);self.assertEqual(len(b.receive_json()['players']),2);a.receive_json()
                        with client.websocket_connect('/ws/TEST88') as c:
                            c.send_json({'token':'c'*32});self.assertEqual(c.receive_json()['type'],'error')
                        r=main.rooms['TEST88'];r['players']['a'*32].update(x=600,y=340);r['players']['b'*32].update(x=600,y=340)
                        a.send_json({'type':'action','action':'bridge'});self.assertEqual(a.receive_json()['world']['coins'],12);self.assertEqual(b.receive_json()['world']['bridge'],1)
                        a.send_json({'type':'look'});self.assertEqual(a.receive_json()['players'][0]['look'],1);b.receive_json()
                        a.send_json({'type':'emote','value':'💛'});self.assertEqual(a.receive_json()['players'][0]['emote'],'💛');b.receive_json()
                        self.assertEqual(main.load('TEST88')['coins'],12)
                        r['players']['a'*32].update(x=360,y=420,cool=0)
                        a.send_json({'type':'action','action':'garden'});self.assertEqual(len(a.receive_json()['world']['plants']),1);b.receive_json()
                        r['world']['plants'][0]=time.time()-1;r['players']['a'*32]['cool']=0
                        a.send_json({'type':'action','action':'garden'});self.assertEqual(a.receive_json()['world']['coins'],17);b.receive_json()
                        r['players']['a'*32].update(x=850,y=480,cool=0)
                        a.send_json({'type':'action','action':'fish'});self.assertGreater(a.receive_json()['players'][0]['fishUntil'],time.time());b.receive_json()
                        r['players']['a'*32].update(fishUntil=time.time()-.1,cool=0)
                        a.send_json({'type':'action','action':'fish'});self.assertEqual(a.receive_json()['world']['coins'],21);b.receive_json()
                        for q in r['players'].values():q.update(x=850,y=200,cool=0)
                        a.send_json({'type':'action','action':'park'});g=a.receive_json()['race'];self.assertIsNotNone(g);b.receive_json()
                        r['race']['start']=time.time()-1;r['players']['a'*32]['cool']=0
                        a.send_json({'type':'star','index':g['target'][0]});self.assertEqual(a.receive_json()['race']['scores'][0],1);b.receive_json()
                        r['race']['end']=time.time()-1
                        a.send_json({'type':'move','dx':0,'dy':0});self.assertEqual(a.receive_json()['world']['coins'],22);b.receive_json()
                    a.receive_json()
                main.rooms.clear()
                with client.websocket_connect('/ws/TEST88') as a:
                    a.send_json({'token':'a'*32});a.receive_json();self.assertEqual(a.receive_json()['world']['coins'],22)
if __name__=='__main__': unittest.main()
