import tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
import main

class Wardrobe(unittest.TestCase):
    def test_selection_sync_validation_legacy_and_persistence(self):
        old=main.DB
        with tempfile.TemporaryDirectory() as d:
            main.DB=Path(d)/'world.db';main.rooms.clear()
            try:
                with TestClient(main.app) as client:
                    with client.websocket_connect('/ws/LOOK99') as a:
                        a.send_json({'token':'a'*32,'name':'A'});a.receive_json();a.receive_json()
                        with client.websocket_connect('/ws/LOOK99') as b:
                            b.send_json({'token':'b'*32,'name':'B'});b.receive_json();b.receive_json();a.receive_json()
                            def look(value):
                                a.send_json(value);sa=a.receive_json();sb=b.receive_json();return sa['players'][0]['look'],sb['players'][0]['look']
                            self.assertEqual(look({'type':'look','index':5}),(5,5))
                            for index in (-1,6,'3',True,None):self.assertEqual(look({'type':'look','index':index}),(5,5))
                            self.assertEqual(look({'type':'look','index':2}),(2,2))
                            self.assertEqual(look({'type':'look'}),(3,3))
                            self.assertEqual(look({'type':'look','index':4}),(4,4))
                            self.assertEqual(main.load('LOOK99')['profiles']['0'],4)
                        a.receive_json()
                    main.rooms.clear()
                    with client.websocket_connect('/ws/LOOK99') as a:
                        a.send_json({'token':'a'*32,'name':'A'});a.receive_json();self.assertEqual(a.receive_json()['players'][0]['look'],4)
            finally:main.rooms.clear();main.DB=old
