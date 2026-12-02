import unittest
import atmosphere as a, main, navigation
from activities import migrate

class Conversation50(unittest.TestCase):
    def setUp(self):
        self.t=2550;self.w=migrate({'coins':0,'materials':0,'bridge':1,'plants':[],'furniture':[]})
        self.n=next(n for n in a.npc_positions(self.t) if n['id']=='walker')
        self.p={'id':0,'scene':'forest','x':self.n['x'],'y':self.n['y']}
        self.q={'id':1,'scene':'forest','x':self.n['x']+20,'y':self.n['y']}
        self.r={'world':self.w,'players':{'a':self.p,'b':self.q}}
    def test_context_and_topics(self):
        d=a.conversation(self.r,self.p,'walker',self.t)
        self.assertIn('你们一起来了',d['line']);self.assertEqual(d['topics'][0]['destination'],'mountain');self.assertEqual(d['quest']['status'],'new')
        self.q['scene']='home';self.assertIn('一个人',a.conversation(self.r,self.p,'walker',self.t)['line'])
    def test_quest_memory_and_no_mutation(self):
        import copy
        self.w['ecology48']={'quests':{'walker':'done'}};before=copy.deepcopy(self.w)
        self.assertIn('谢谢你们',a.conversation(self.r,self.p,'walker',self.t)['line']);self.assertEqual(self.w,before)
    def test_validation(self):
        self.assertIn('error',a.conversation(self.r,self.p,[],self.t));self.p['x']=990
        self.assertIn('走近',a.conversation(self.r,self.p,'walker',self.t)['error']);self.p.update(x=self.n['x'],scene='home');self.assertIn('error',a.conversation(self.r,self.p,'walker',self.t))
        self.p['scene']='forest';self.r['invite']={'id':'test'};self.assertIn('结束',a.conversation(self.r,self.p,'walker',self.t)['error'])
    def test_all_npcs_have_topics(self):
        for n in a.npc_positions(self.t):
            self.p.update(scene=n['scene'],x=n['x'],y=n['y']);d=a.conversation(self.r,self.p,n['id'],self.t);self.assertEqual(len(d['topics']),2);self.assertIn(d['topics'][0]['destination'],navigation.NAMES)
    def test_weather_and_time(self):
        from unittest.mock import patch
        with patch.object(a,'clock',return_value={'phase':'night','weather':'clear'}):self.assertIn('夜深',a.conversation(self.r,self.p,'walker',self.t)['line'])
        with patch.object(a,'clock',return_value={'phase':'day','weather':'rain'}):self.assertIn('下雨',a.conversation(self.r,self.p,'walker',self.t)['line'])
