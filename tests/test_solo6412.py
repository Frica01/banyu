import unittest
import main, party, combat, adventure
from activities import migrate

class SoloChallenges(unittest.TestCase):
    def setUp(self):
        self.p={'id':0,'name':'A','scene':'park','x':600,'y':365}
        self.r={'world':migrate({'mode':'solo','coins':0}),'players':{'a':self.p}}
        self.t=1000
    def start(self,mode):
        self.assertEqual(main.invite_action(self.r,self.p,{'type':'party_invite','mode':mode},self.t),'个人挑战开始')
        self.assertFalse(self.r.get('invite'));self.t+=3;party.step(self.r,self.t);return self.r['party']
    def at(self,point):self.p.update(x=point[0],y=point[1])
    def act(self,action):
        self.t+=.4;return party.handle(self.r,self.p,{'action':action},self.t)
    def station(self,key):self.at(party.STATIONS[key]);return self.act('use')
    def test_kitchen_single_cook(self):
        g=self.start('kitchen');self.assertEqual(len(g['orders']),2)
        for order in g['orders']:
            self.station(order);self.station('cut');self.station('stove');self.t+=3;self.station('stove');self.station('serve')
        self.assertTrue(g['result']['success']);self.assertEqual(self.r['world']['coins'],5)
        self.assertFalse(party.finish(self.r,self.t,True));self.assertEqual(self.r['world']['coins'],5)
    def test_race_checkpoints(self):
        g=self.start('race');self.at(party.CHECKPOINTS[2]);party.step(self.r,self.t+.1);self.assertEqual(g['cars']['0']['checkpoint'],0)
        for _ in range(2):
            for cp in party.CHECKPOINTS:self.at(cp);self.t+=.1;party.step(self.r,self.t)
        self.assertTrue(g['result']['success']);self.assertIsNone(g['result']['winner']);self.assertEqual(g['scores'][0],2)
    def test_arena_goal_timeout_and_push(self):
        g=self.start('arena');self.assertIsNone(self.act('push'));g['scores'][0]=9;self.at(party.GEMS[0]);party.step(self.r,self.t+.1);self.assertTrue(g['result']['success']);self.assertIsNone(g['result']['winner'])
        party.lobby(self.r);g=self.start('arena');party.step(self.r,g['end']);self.assertFalse(g['result']['success']);self.assertEqual(self.r['world']['coins'],5)
    def test_puzzle_latched_plates_carry(self):
        g=self.start('puzzle');self.at(party.PLATES[0]);party.step(self.r,self.t+.1);self.assertFalse(g['open']);self.at(party.PLATES[1]);party.step(self.r,self.t+.2);self.assertTrue(g['open']);self.at(party.CRATE);self.act('use');self.at(party.GOAL);party.step(self.r,self.t+.3);self.assertTrue(g['result']['success'])
    def test_cancel_and_busy(self):
        self.start('race');self.assertIn('结束',main.invite_action(self.r,self.p,{'type':'party_invite','mode':'kitchen'},self.t));self.act('cancel');self.assertFalse(self.r.get('party'));self.assertEqual(self.r['world']['coins'],0)
    def expedition(self,mode='dungeon',**kw):
        self.p.update(scene='home',x=360,y=310)
        self.assertEqual(main.invite_action(self.r,self.p,{'type':'combat_start','mode':mode,**kw},self.t),'个人远征开始');return self.r['combat']
    def test_classic_defense_role_and_exit(self):
        g=self.expedition('defense',role='ranger');self.assertEqual(list(g['actors']),['0']);self.assertEqual(g['actors']['0']['role'],'ranger');combat.step(self.r,self.t+.1);self.assertEqual(len(g['enemies']),2);self.assertEqual(main.invite_action(self.r,self.p,{'type':'combat_leave'},self.t+1),'已返回个人小岛');self.assertIsNone(self.r['combat']);self.assertEqual(self.r['world']['coins'],0)
    def test_adventure_gate_and_ward(self):
        g=self.expedition(difficulty='normal');self.assertEqual(len(g['enemies']),2)
        for e in g['enemies']:e['hp']=0
        adventure.update(g);a=g['actors']['0'];a.update(x=adventure.GATE['x'],y=adventure.GATE['y']);self.assertTrue(adventure.confirm(g,0,0,self.t+1));self.assertEqual(g['adventure']['index'],1)
        adventure.enter(g,3,self.t+2);boss=next(e for e in g['enemies'] if e['boss']);boss['hp']=round(boss['max']*.6);combat.update_sigils(g,boss,self.t+3);self.assertEqual(len(g['sigils']['pads']),1);a.update(x=500,y=470);combat.update_sigils(g,boss,self.t+4);self.assertNotIn('sigils',g);self.assertEqual(g['wardsBroken'],1)
    def test_duo_offline_not_solo(self):
        self.r['world']['mode']='duo';self.assertFalse(party.ready(self.r));self.p['scene']='home';self.assertFalse(combat.start(self.r,'dungeon',self.t))
    def test_invalid_role_rejected(self):
        self.p['scene']='home';self.assertEqual(main.invite_action(self.r,self.p,{'type':'combat_start','mode':'dungeon','role':[]},self.t),'未知职业');self.assertFalse(self.r.get('combat'))
