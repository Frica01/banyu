import unittest, tempfile, time, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import combat, main
from activities import migrate
from fastapi.testclient import TestClient

class Battle(unittest.TestCase):
    def setUp(self):
        self.p=[{'id':i,'name':str(i),'x':350+i*30,'y':310} for i in range(2)]
        self.r={'players':dict(enumerate(self.p)),'world':migrate({'coins':100}), 'race':None,'activity':None}
        self.t=100; combat.start(self.r,'dungeon',self.t,{'0':'ranger','1':'support'});self.g=self.r['combat'];self.a,self.b=self.g['actors'].values();self.g['wave']=1;self.g['next']=999
    def send(self,slot,kind,t=100,**kw):return combat.input_action(self.r,self.p[slot],{'type':'combat_'+kind,**kw},t)
    def enemy(self,x,y,hp=100):
        e={'id':'test','x':x,'y':y,'hp':hp,'max':hp,'boss':False,'next':999,'breed':'guard','cast':None};self.g['enemies']=[e];return e
    def test_projectile_travel_hit(self):
        e=self.enemy(620,440);self.assertTrue(self.send(0,'attack',manual=True,ax=1,ay=0));self.assertEqual(e['hp'],100);self.assertEqual(len(self.g['shots']),1)
        for i in range(1,7):combat.step_shots(self.g,100+i*.08,.08)
        self.assertEqual(e['hp'],81);self.assertFalse(self.g['shots'])
    def test_v30_projectile_role_and_cast_heading(self):
        self.enemy(620,440)
        self.assertTrue(self.send(0,'skill',manual=True,ax=0,ay=-1))
        self.assertEqual(self.a['dir'],[0,-1])
        self.assertEqual(len(self.g['shots']),3)
        self.assertTrue(all(s['role']=='ranger' and not s['enemy'] for s in self.g['shots']))
    def test_v30_enemy_projectile_role_is_none(self):
        enemy=self.enemy(320,200)
        combat.shoot(self.g,enemy,(0,1),100,10,340,280,enemy=True)
        self.assertIsNone(self.g['shots'][0]['role'])
        self.assertTrue(self.g['shots'][0]['enemy'])
    def test_manual_miss_range_and_cooldown(self):
        e=self.enemy(620,440);self.send(0,'attack',manual=True,ax=0,ay=-1);self.assertFalse(self.send(0,'attack',t=100.1))
        for i in range(10):combat.step_shots(self.g,100+i*.08,.08)
        self.assertEqual(e['hp'],100);self.assertFalse(self.g['shots']);self.assertFalse(self.send(0,'move',dx=float('inf')))
    def test_support_heal_shield_buffs_revive(self):
        self.a['hp']=30;self.send(1,'skill');self.assertEqual(self.a['hp'],62);self.send(1,'skill2');self.assertEqual(self.a['barrier'],30)
        combat.hurt(self.g,self.a,30,101);self.assertEqual(self.a['hp'],62);self.assertEqual(self.a['barrier'],9)
        self.send(1,'skill3');self.assertTrue(combat.active(self.a,'power',102));self.assertEqual(combat.damage(self.a,102,20),24)
        self.a['hp']=0;self.send(1,'ultimate');self.assertEqual(self.a['hp'],45)
        combat.step(self.r,110);self.assertFalse(self.a['buffs']);self.assertEqual(self.a['barrier'],0)
    def test_dash_continuous_and_hold(self):
        self.enemy(620,440);self.a['dir']=[1,0];x=self.a['x'];self.send(0,'dash');self.assertEqual(self.a['x'],x)
        self.send(0,'aim',hold=True,manual=True,ax=1,ay=0);combat.step(self.r,100.08);self.assertGreater(self.a['x'],x);self.assertLess(self.a['x'],x+105);self.assertTrue(self.g['shots'])
    def test_enemy_projectile_dodge(self):
        e=self.enemy(320,200);combat.shoot(self.g,e,(0,1),100,10,340,280,enemy=True);self.a['x']=500
        for i in range(15):combat.step_shots(self.g,100+i*.08,.08)
        self.assertEqual(self.a['hp'],self.a['max'])
    def test_win_once(self):
        self.g['wave']=3;self.g['enemies']=[];self.assertTrue(combat.step(self.r,100.1));self.assertEqual(self.r['world']['coins'],135);combat.step(self.r,100.2);self.assertEqual(self.r['world']['coins'],135)
    def test_defense_build_upgrade(self):
        self.r['combat']=None;combat.start(self.r,'defense',100);g=self.r['combat'];a=g['actors']['0'];a.update(x=300,y=300)
        self.assertTrue(self.send(0,'build'));self.assertFalse(self.send(0,'build'));self.assertTrue(self.send(0,'upgrade_tower'));self.assertEqual(g['towers'][0]['level'],2);self.assertEqual(g['supply'],2)
    def test_target_lock(self):
        e=self.enemy(620,440);self.assertFalse(self.send(0,'lock',target='unknown'));self.assertTrue(self.send(0,'lock',target='test'));self.send(0,'attack');self.assertGreater(self.g['shots'][0]['dx'],.9)
    def test_role_skills(self):
        for role in combat.ROLES:
            self.r['combat']=None;combat.start(self.r,'dungeon',100,{'0':role,'1':'support'});g=self.r['combat'];a=g['actors']['0'];g['enemies']=[{'id':'dummy','x':a['x']+90,'y':a['y'],'hp':300,'max':300,'boss':False}]
            for skill in ['attack','skill','skill2','skill3','ultimate','dash']:self.assertTrue(self.send(0,skill))

class Invitations(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();main.DB=Path(self.tmp.name)/'db';main.rooms.clear();self.r=main.room('TEST26');self.p=[{'id':i,'name':str(i),'x':350+i*30,'y':310} for i in range(2)];self.r['players']=dict(enumerate(self.p))
    def tearDown(self):main.rooms.clear();self.tmp.cleanup()
    def send(self,slot,kind,t=100,**kw):return main.invite_action(self.r,self.p[slot],{'type':kind,**kw},t)
    def test_accept_ready_countdown(self):
        self.send(0,'combat_start',mode='dungeon');i=self.r['invite']['id'];self.assertIsNone(self.r.get('combat'));self.send(0,'invite_accept',id=i);self.assertEqual(self.r['invite']['phase'],'pending')
        self.send(1,'invite_accept',id=i);self.send(0,'invite_role',id=i,role='arcanist');self.send(0,'invite_ready',id=i);self.send(1,'invite_ready',id=i);main.advance_invite(self.r,102.99);self.assertIsNone(self.r.get('combat'));main.advance_invite(self.r,103);self.assertEqual(self.r['combat']['actors']['0']['role'],'arcanist')
    def test_reject_and_timeout(self):
        self.send(0,'interaction',action='hug');i=self.r['invite']['id'];self.send(1,'invite_reject',id=i);self.assertIsNone(self.r['invite']);self.assertIsNone(self.r['bond']);self.send(0,'interaction',action='hand');main.advance_invite(self.r,115);self.assertIsNone(self.r['invite'])
    def test_reconnect_pause(self):
        combat.start(self.r,'dungeon',100);g=self.r['combat'];g['pausedAt']=101;g['actors']['1']['online']=False;combat.step(self.r,110);self.assertEqual(g['wave'],0);main.resume_combat(self.r,1,111);self.assertNotIn('pausedAt',g);self.assertEqual(g['end'],290);self.assertTrue(g['actors']['1']['online'])
    def test_leave_needs_consent(self):
        combat.start(self.r,'dungeon',100);self.send(0,'combat_leave');self.assertIsNotNone(self.r['combat']);i=self.r['invite']['id'];self.send(1,'invite_accept',id=i);self.assertIsNone(self.r['combat'])
    def test_websocket_invite(self):
        main.rooms.clear()
        with TestClient(main.app) as c:
            with c.websocket_connect('/ws/WS2026') as a:
                a.send_json({'token':'a'*32});a.receive_json();a.receive_json()
                with c.websocket_connect('/ws/WS2026') as b:
                    b.send_json({'token':'b'*32});b.receive_json();b.receive_json();a.receive_json()
                    a.send_json({'type':'combat_start','mode':'dungeon'});inv=b.receive_json()['invite'];self.assertEqual(inv['by'],0);b.send_json({'type':'invite_accept','id':inv['id']});
                    for _ in range(20):
                        s=b.receive_json()
                        if s['invite']['phase']=='ready':break
                    self.assertEqual(s['invite']['phase'],'ready');self.assertIsNone(s['combat'])

if __name__=='__main__':unittest.main()
