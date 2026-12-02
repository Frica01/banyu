import tempfile, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
import main
class TrailTest(unittest.TestCase):
    def test_trail(self):
        with tempfile.TemporaryDirectory() as d:
            main.DB=Path(d)/'world.db';main.rooms.clear()
            with TestClient(main.app) as c:
                with c.websocket_connect('/ws/HIKE88') as a:
                    a.send_json({'token':'a'*32});a.receive_json();a.receive_json()
                    a.send_json({'type':'trail_check'});self.assertEqual(a.receive_json()['world']['trail']['step'],0)
                    with c.websocket_connect('/ws/HIKE88') as b:
                        b.send_json({'token':'b'*32});b.receive_json();b.receive_json();a.receive_json()
                        r=main.rooms['HIKE88']
                        for lap in range(2):
                            for x,y in main.TRAIL:
                                for p in r['players'].values(): p.update(x=x,y=y,cool=0)
                                a.send_json({'type':'trail_check'});s=a.receive_json();self.assertEqual(s['world']['trail'],b.receive_json()['world']['trail'])
                            self.assertEqual(s['world']['coins'],20)
                        self.assertEqual(main.load('HIKE88')['trail']['completed'],2)
