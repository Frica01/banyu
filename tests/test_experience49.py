"""4.9: server-side expiry, safe resource limits and legacy isolation."""
import tempfile,time,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from unittest.mock import patch
import main,combat,life

class Experience49(unittest.TestCase):
    def test_legacy_settlement_once(self):
        r={'world':{'coins':2,'events':[]},'activity':None,'race':{'end':100,'scores':[2,3]}}
        self.assertFalse(main.settle_legacy(r,99.9));self.assertTrue(main.settle_legacy(r,100));self.assertEqual(r['world']['coins'],7);self.assertIsNone(r['race']);self.assertFalse(main.settle_legacy(r,101));self.assertEqual(r['world']['coins'],7)
    def test_activity_timeout_no_reward(self):
        r={'world':{'coins':9,'events':[]},'activity':{'kind':'kitchen','end':100},'race':None}
        self.assertTrue(main.settle_legacy(r,100));self.assertIsNone(r['activity']);self.assertEqual(r['world']['coins'],9)
    def test_legacy_isolation(self):
        for kind in ('action','explore','trail_check','decorate','star','activity_start','album'):
            self.assertTrue(main.legacy_blocked({'combat':{'phase':'playing'}},kind));self.assertTrue(main.legacy_blocked({'party':{'phase':'playing'}},kind));self.assertFalse(main.legacy_blocked({},kind))
        self.assertFalse(main.legacy_blocked({'party':{'mode':'race'}},'move'));self.assertTrue(main.legacy_blocked({'combat':{'phase':'won'}},'move'));self.assertFalse(main.legacy_blocked({'combat':{'phase':'playing'}},'combat_move'))
    def test_idle_suppression_and_vectors(self):
        self.assertTrue(main.idle_move('move',(0,0),False,{}));self.assertFalse(main.idle_move('move',(0,0),True,{}));self.assertFalse(main.idle_move('move',(0,0),False,{'party':{'mode':'race'}}));self.assertFalse(main.idle_move('move',(1,0),False,{}));self.assertFalse(main.idle_move('ping',None,False,{}))
        for v in (None,[],{},float('inf'),float('nan'),10**400):self.assertIsNone(combat.vec(v,0))
    def test_socket_limits_and_recast(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(main,'DB',Path(tmp)/'world.db'),patch.object(main,'rooms',{}):
            with TestClient(main.app) as client,client.websocket_connect('/ws/PLAY49') as a:
                a.send_json({'token':'a'*32});a.receive_json();a.receive_json();r=main.rooms['PLAY49'];p=r['players']['a'*32];w=r['world'];d=life.data(w)
                def until(check):
                    for _ in range(40):
                        msg=a.receive_json()
                        if msg.get('type')=='state' and check(msg):return msg
                    self.fail('expected state not received')
                # Malformed movement must not disconnect or mutate the player.
                before=(p['x'],p['y']);a.send_json({'type':'move','dx':[],'dy':0});a.send_json({'type':'ping'})
                while a.receive_json()['type']!='pong':pass
                self.assertEqual((p['x'],p['y']),before)
                # A full inventory never silently consumes a mature flower.
                p.update(x=360,y=420,cool=0);d['herbs']=99;w['plants']=[time.time()-1]
                a.send_json({'type':'action','action':'garden'});s=until(lambda s:'香草库存已满' in s['world']['events'][-1]);self.assertEqual(s['world']['coins'],0);self.assertEqual(len(s['world']['plants']),1)
                p['cool']=0;d['herbs']=98;a.send_json({'type':'action','action':'garden'});s=until(lambda s:s['world']['coins']==5);self.assertEqual(s['world']['life']['herbs'],99);self.assertFalse(s['world']['plants'])
                # Full fish storage prevents casting; expired bite can immediately recast.
                p.update(x=850,y=480,cool=0);d['fish']=99;a.send_json({'type':'action','action':'fish'});s=until(lambda s:'鲜鱼库存已满' in s['world']['events'][-1]);self.assertEqual(s['players'][0]['fishUntil'],0)
                p.update(fishUntil=time.time()-4,cool=0);d['fish']=98;a.send_json({'type':'action','action':'fish'});s=until(lambda s:s['players'][0]['fishUntil']>time.time());self.assertEqual(s['world']['life']['fish'],98)
    def test_timer_without_any_packets(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(main,'DB',Path(tmp)/'world.db'),patch.object(main,'rooms',{}):
            with TestClient(main.app) as client,client.websocket_connect('/ws/TIME49') as a:
                a.send_json({'token':'a'*32});a.receive_json();a.receive_json();r=main.rooms['TIME49'];r['race']={'end':time.time()+.2,'start':time.time()-1,'scores':[2,1],'target':[0,1]}
                for _ in range(10):
                    msg=a.receive_json()
                    if msg.get('type')=='state' and msg['race'] is None and msg['world']['coins']==3:break
                else:self.fail('timer did not settle autonomously')
                self.assertEqual(main.load('TIME49')['coins'],3)
