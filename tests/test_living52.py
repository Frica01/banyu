import unittest, math
from unittest.mock import patch
import atmosphere as a, life, main
from activities import migrate

class Living52(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':25,'materials':10,'bridge':1,'plants':[],'furniture':[],'interior':[{'slot':4,'item':'sofa'}]})
        self.p={'id':0,'scene':'interior','x':578,'y':400};self.q={'id':1,'scene':'interior','x':622,'y':400};self.r={'world':self.w,'players':{'a':self.p,'b':self.q}};self.t=2400
    def test_schedule_walkable_and_continuous(self):
        states=set();last={}
        for i in range(1201):
            for n in a.npc_positions(i*.25):
                self.assertTrue(a.valid(self.r,n['scene'],n['x'],n['y'],main.walkable));states.add(n['routine']);pos=(n['x'],n['y']);key=n['id']
                if key in last:self.assertLess(math.dist(pos,last[key]),8)
                last[key]=pos
        self.assertEqual(states,{'return','rest','walk','work'})
    def test_distinct_seats_and_release(self):
        for p in (self.p,self.q):self.assertEqual(life.handle(self.r,p,{'action':'use','slot':4},self.t),'坐下休息');self.assertTrue(life.walkable(self.w,p['x'],p['y']));self.assertEqual(p['lifePose']['kind'],'sit')
        self.assertGreater(math.dist((self.p['x'],self.p['y']),(self.q['x'],self.q['y'])),40)
        self.assertEqual(life.handle(self.r,self.p,{'action':'use','slot':4},self.t+1),'结束家具互动');self.assertNotIn('lifePose',self.p);self.assertIn('lifePose',self.q)
    def test_furniture_removed_or_scene_changed(self):
        life.handle(self.r,self.p,{'action':'use','slot':4},self.t);self.w['interior'].clear();life.clear_stale_pose(self.r,self.p,self.t+1);self.assertNotIn('lifePose',self.p)
        life.mark_pose(self.q,'cook',self.t,2);self.q['scene']='home';life.clear_stale_pose(self.r,self.q,self.t+1);self.assertNotIn('lifePose',self.q)
    def test_no_pose_for_failed_cook(self):
        self.p.update(x=805,y=240);self.assertIn('不足',life.handle(self.r,self.p,{'action':'cook','recipe':'fish_stew'},self.t));self.assertNotIn('lifePose',self.p)
        life.data(self.w).update(fish=1,herbs=1);life.handle(self.r,self.p,{'action':'cook','recipe':'fish_stew'},self.t+1);self.assertEqual(self.p['lifePose']['kind'],'cook');life.clear_stale_pose(self.r,self.p,self.t+4);self.assertNotIn('lifePose',self.p)
    def test_rain_opt_in_and_cleanup(self):
        self.p.update(scene='home',x=460,y=310);self.q.update(scene='home',x=500,y=310)
        with patch.object(a,'clock',return_value={'weather':'rain'}):
            a.handle(self.r,self.p,{'action':'umbrella'},self.t,main.walkable);self.assertTrue(self.p['umbrella']);self.assertNotIn('umbrella',self.q)
            a.handle(self.r,self.q,{'action':'umbrella'},self.t,main.walkable);self.assertTrue(self.q['umbrella']);self.q['scene']='interior';a.step(self.r,self.t+1,main.walkable);self.assertNotIn('umbrella',self.q)
        with patch.object(a,'clock',return_value={'weather':'clear'}):a.step(self.r,self.t+2,main.walkable);self.assertNotIn('umbrella',self.p);self.assertIn('雨天',a.handle(self.r,self.p,{'action':'umbrella'},self.t+3,main.walkable))
        self.assertNotIn('lifePose',self.w);self.assertNotIn('umbrella',self.w)
