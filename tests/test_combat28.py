import unittest, tempfile, sys, math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import combat,main
from activities import migrate

class Combat28(unittest.TestCase):
    def setUp(self):
        self.p=[{'id':i} for i in range(2)];self.r={'players':dict(enumerate(self.p)),'world':migrate({'coins':100})}
        combat.start(self.r,'dungeon',100,{'0':'ranger','1':'support'});self.g=self.r['combat'];self.a=self.g['actors']['0'];self.b=self.g['actors']['1'];self.g.update(wave=1,next=999)
    def test_dash_cannot_tunnel(self):
        self.a.update(x=180,y=310);combat.move(self.a,140,0,self.g);self.assertLessEqual(self.a['x'],202);self.assertTrue(combat.clear_point(self.g,self.a['x'],self.a['y']))
    def test_slide_along_pillar(self):
        self.a.update(x=200,y=310);combat.move(self.a,30,50,self.g);self.assertGreater(self.a['y'],345);self.assertTrue(combat.clear_point(self.g,self.a['x'],self.a['y']))
    def test_enemy_routes_around_pillar(self):
        a={'x':150,'y':310};b={'x':350,'y':310};ys=[]
        for _ in range(180):
            if combat.distance(a,b)<30:break
            dx,dy=combat.route_direction(self.g,a,b);combat.move(a,dx*4,dy*4,self.g);ys.append(a['y']);self.assertTrue(combat.clear_point(self.g,a['x'],a['y']))
        self.assertLess(combat.distance(a,b),30);self.assertGreater(max(abs(y-310) for y in ys),45)
    def test_wall_stops_projectile(self):
        self.a.update(x=150,y=310);e={'id':'dummy','x':350,'y':310,'hp':100,'max':100,'boss':False};self.g['enemies']=[e];combat.shoot(self.g,self.a,(1,0),100,19,440,690);combat.step_shots(self.g,100.4,.4);self.assertEqual(e['hp'],100);self.assertFalse(self.g['shots']);self.assertTrue(any(f['kind']=='wall_hit' for f in self.g['fx']))
    def test_enemy_in_front_of_wall_hit_first(self):
        self.a.update(x=100,y=310);e={'id':'dummy','x':150,'y':310,'hp':10,'max':10,'boss':False};self.g['enemies']=[e];combat.shoot(self.g,self.a,(1,0),100,19,440,690);combat.step_shots(self.g,100.4,.4);self.assertEqual(e['hp'],0);self.assertEqual(self.g['stats']['0']['damage'],10);self.assertEqual(self.g['stats']['0']['kills'],1)
    def test_support_actual_heal_and_absorption(self):
        self.a['hp']=90;combat.cast_skill(self.g,self.b,100,'skill');self.assertEqual(self.g['stats']['1']['healing'],5);combat.cast_skill(self.g,self.b,100,'skill2');combat.hurt(self.g,self.a,50,101);self.assertEqual(self.g['stats']['0']['absorbed'],30);self.assertEqual(self.g['stats']['0']['taken'],5)
    def test_report_persist_and_reward_once(self):
        self.g.update(wave=3,enemies=[]);self.g['stats']['0']['damage']=123;self.assertTrue(combat.step(self.r,101));self.assertEqual(self.r['world']['lastCombat']['stats']['0']['damage'],123);self.assertFalse(combat.step(self.r,102));self.assertEqual(self.r['world']['coins'],135)
        with tempfile.TemporaryDirectory() as tmp:
            old=main.DB
            try:
                main.DB=Path(tmp)/'db';main.load('TEST28');self.r['code']='TEST28';main.save(self.r);self.assertEqual(main.load('TEST28')['lastCombat']['result'],'won')
            finally:main.DB=old
    def test_tower_contribution(self):
        self.r['combat']=None;combat.start(self.r,'defense',100);g=self.r['combat'];g['actors']['0'].update(x=300,y=300);self.assertTrue(combat.input_action(self.r,self.p[0],{'type':'combat_build'},100));g['enemies']=[dict(id='dummy',x=350,y=300,hp=100)];combat.step_towers(g,100);self.assertEqual(g['stats']['0']['damage'],12)
    def test_defense_no_pillars(self):
        self.r['combat']=None;combat.start(self.r,'defense',100);self.assertEqual(self.r['combat']['obstacles'],[])
if __name__=='__main__':unittest.main()
