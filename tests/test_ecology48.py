import unittest
import atmosphere as a, main, life, navigation
from activities import migrate
class EcologyTests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':0,'materials':0,'bridge':1,'plants':[],'furniture':[]});self.w['unlocked']=['forest','mountain'];self.w['secrets41']={'found':['clue']};self.p={'id':0,'scene':'forest','x':520,'y':365};self.q={'id':1,**{k:v for k,v in self.p.items() if k!='id'}};self.r={'world':self.w,'players':{'a':self.p,'b':self.q}};self.t=2400
    def act(self,p,action,key,t=None):
        self.t=self.t+1 if t is None else t
        return a.handle(self.r,p,{'action':action,'target':key},self.t,main.walkable)
    def npc(self,p,key):
        n=next(n for n in a.npc_positions(self.t+1) if n['id']==key);p.update(scene=n['scene'],x=n['x'],y=n['y'])
    def test_nodes_walkable(self):
        for s,xy,*_ in [*a.RESOURCES.values(),*a.WILDLIFE.values()]:self.assertTrue(navigation.walkable(s,*xy))
    def test_shared_gather_cooldown(self):
        self.assertIn('采集',self.act(self.p,'gather','forest_herb'));self.assertIn('恢复',self.act(self.q,'gather','forest_herb'));self.assertEqual(life.data(self.w)['herbs'],2)
        self.assertIn('采集',self.act(self.q,'gather','forest_herb',self.t+120));self.assertEqual(life.data(self.w)['herbs'],4)
    def test_resource_distance_and_cap(self):
        self.p['x']=900;self.assertIn('走近',self.act(self.p,'gather','forest_herb'));self.p['x']=520;life.data(self.w)['herbs']=98;self.assertIn('已满',self.act(self.p,'gather','forest_herb'));self.assertNotIn('forest_herb',a.ecology_data(self.w)['gathered'])
    def test_wildlife_time_weather(self):
        self.p.update(x=520,y=475);self.assertIn('暂未',self.act(self.p,'observe','firefly',2550));self.assertIn('收录',self.act(self.p,'observe','firefly',2700));self.assertTrue(a.wildlife_visible('rain',{'phase':'day','weather':'rain'}));self.assertFalse(a.wildlife_visible('rain',{'phase':'night','weather':'clear'}))
    def test_observation_unique(self):
        self.p.update(x=755,y=295);self.q.update(x=755,y=295);self.act(self.p,'observe','rabbit');self.act(self.q,'observe','rabbit');self.assertEqual(len([v for v in self.w['exploration']['journal'] if v['kind']=='wildlife']),1)
    def test_revisit_is_read_only(self):
        import copy
        self.p.update(x=755,y=295);self.q.update(x=755,y=295)
        self.assertIn('收录',self.act(self.p,'observe','rabbit'))
        before=copy.deepcopy(self.w)
        self.assertIn('再次观察',self.act(self.q,'observe','rabbit'))
        self.assertEqual(before,self.w)
        self.q.update(x=980,y=500)
        self.assertIn('走近',self.act(self.q,'observe','rabbit'))
        self.assertEqual(before,self.w)
    def test_quest_shared_and_once(self):
        self.npc(self.p,'walker');self.assertIn('接受',self.act(self.p,'quest_accept','walker'));self.npc(self.q,'walker');self.assertIn('尚未',self.act(self.q,'quest_complete','walker'));self.p.update(scene='forest',x=755,y=295);self.act(self.p,'observe','rabbit');self.npc(self.q,'walker');self.assertIn('完成',self.act(self.q,'quest_complete','walker'));self.assertEqual((self.w['coins'],self.w['materials']),(4,1));self.npc(self.p,'walker');self.act(self.p,'quest_complete','walker');self.assertEqual(self.w['coins'],4)
    def test_stock_consumption_and_busy(self):
        self.npc(self.p,'vendor');self.act(self.p,'quest_accept','vendor');self.npc(self.p,'vendor');self.assertIn('备齐',self.act(self.p,'quest_complete','vendor'));life.data(self.w)['herbs']=2;self.npc(self.p,'vendor');self.act(self.p,'quest_complete','vendor');self.assertEqual(life.data(self.w)['herbs'],0);self.assertEqual(self.w['coins'],6);self.r['invite']={ 'id':'x'};self.assertIn('结束',self.act(self.p,'quest_accept','smith'))
    def test_locked_cave_and_invalid_target(self):
        self.w['secrets41']['found']=[];self.p.update(scene='cave',x=550,y=295);self.assertIn('走近',self.act(self.p,'gather','cave_ore'));self.assertNotIn('cave_ore',[v['id'] for v in a.ecology_snapshot(self.w,self.t)['resources']]);self.assertIn('未知',self.act(self.p,'gather',[]))

    def test_nature_anecdotes_revisit_no_rewards_no_history(self):
        from copy import deepcopy
        from unittest.mock import patch
        for key,(scene,point,name,condition) in a.WILDLIFE.items():
            self.p.update(scene=scene,x=point[0],y=point[1])
            self.q.update(scene=scene,x=point[0],y=point[1])
            phase='night' if condition=='night' else 'day'
            weather='rain' if condition=='rain' else 'clear'
            t=self.t+1
            c={**a.clock(t),'phase':phase,'weather':weather}
            with patch.object(a,'clock',return_value=c):
                self.assertIn('收录',self.act(self.p,'observe',key,t))
            before=deepcopy(self.w);messages=[]
            for day in (0,1):
                c.update(day=day,season='spring')
                with patch.object(a,'clock',return_value=c):
                    first=self.act(self.p,'observe',key)
                    second=self.act(self.q,'observe',key)
                    self.assertEqual(first,second)
                    self.assertIn(a.nature_anecdote(key,c),first)
                    self.assertIn('无重复奖励',first)
                    messages.append(first)
                    self.assertEqual(before,self.w)
            self.assertNotEqual(*messages)
            self.q['x']+=200
            self.assertIn('走近',self.act(self.q,'observe',key))
            self.assertEqual(before,self.w)
