import unittest,time
import main,life,town,exploration,hearth60,memories60,navigation
from activities import migrate

class SoloTests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'mode':'solo','coins':30,'materials':2,'bridge':1,'plants':[],'furniture':[],'life':{'fish':2,'herbs':2},'interior':[{'item':'table','slot':0,'pos':[520,350]}]})
        self.p={'id':0,'name':'A','scene':'town','x':870,'y':460}
        self.r={'world':self.w,'players':{'a':self.p},'bond':None,'invite':None}
    def test_mode_not_inferred_from_online_count(self):
        self.assertEqual(life.required_players(self.r),1);self.w.pop('mode');self.assertEqual(life.required_players(self.r),2);self.assertFalse(town.can_sail(self.r))
    def test_solo_voyage_land_cache_and_return(self):
        self.assertIn('独自出海',main.invite_action(self.r,self.p,{'type':'town_invite','destination':'fern'},100));self.assertEqual(self.p['scene'],'sea');self.assertIsNone(self.r['invite'])
        self.p.update(x=540,y=395);self.assertIn('蕨语岛',exploration.handle(self.r,self.p,{'action':'land'},101));self.assertEqual(self.p['scene'],'island')
        self.p.update(x=820,y=260);exploration.handle(self.r,self.p,{'action':'island_cache'},102);self.assertTrue(self.r['voyage33']['collected'])
        coins=self.w['coins'];exploration.handle(self.r,self.p,{'action':'island_cache'},103);self.assertEqual(self.w['coins'],coins)
        self.p.update(x=290,y=480);exploration.handle(self.r,self.p,{'action':'embark'},104);self.assertEqual(self.p['scene'],'sea')
        self.p.update(x=260,y=475);town.handle(self.r,self.p,{'action':'dock'},105);self.assertEqual(self.p['scene'],'town')
    def test_solo_voyage_checks_proximity_and_invite(self):
        self.p.update(x=240,y=505);self.assertIn('码头',main.invite_action(self.r,self.p,{'type':'town_invite'},100));self.assertFalse(self.r['bond'])
        self.assertIn('伙伴',main.new_invite(self.r,self.p,'pat',100));self.assertIsNone(self.r['invite'])
    def test_solo_one_portion(self):
        self.p.update(scene='interior',x=800,y=280);d=hearth60.data(self.w)
        def act(a,t,**kw):return hearth60.handle(self.r,self.p,{'action':a,'revision':d['revision'],**kw},t)[0]
        self.assertTrue(act('start',100,recipe='tea'))
        for i,step in enumerate(('wash','cut','cook')):self.assertTrue(act('step',101+i,step=step))
        self.p.update(x=498,y=390);self.assertTrue(act('serve',105,slot=0));self.assertTrue(act('eat',106,slot=0));self.assertNotIn('supper60',self.w['interior'][0]);self.assertFalse(act('eat',107,slot=0))
    def test_solo_letter_requires_due_time(self):
        self.assertTrue(memories60.handle(self.r,self.p,{'action':'letter','title':'未来','text':'你好','open_at':110},100)[0]);v=memories60.view(self.w,0,{'tab':'letters'},100)['items'][0];self.assertNotIn('text',v);key=v['id'];self.assertFalse(memories60.handle(self.r,self.p,{'action':'open','id':key},109)[0]);self.assertTrue(memories60.handle(self.r,self.p,{'action':'open','id':key},110)[0]);self.assertEqual(memories60.view(self.w,0,{'tab':'letters'},110)['items'][0]['text'],'你好')
    def test_solo_cave_reward_once(self):
        self.w['secrets41']={'found':['clue'],'events':0,'last_event':-1};self.p.update(scene='cave',x=865,y=300);before=self.w['coins'];navigation.discover(self.r,self.p,'cache',100);self.assertEqual(self.w['coins'],before+12);navigation.discover(self.r,self.p,'cache',101);self.assertEqual(self.w['coins'],before+12)
