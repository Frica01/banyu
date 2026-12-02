import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import combat
from activities import migrate
class UpgradeTests(unittest.TestCase):
    def setUp(self):
        self.p=[{'id':i} for i in range(2)];self.r={'players':dict(enumerate(self.p)),'world':migrate({'coins':100})};combat.start(self.r,'defense',100);self.g=self.r['combat'];self.a=self.g['actors']['0'];self.a.update(x=300,y=300);self.g.update(wave=3,next=999)
    def action(self,k,**kw):return combat.input_action(self.r,self.p[0],{'type':'combat_'+k,**kw},100)
    def enemy(self,id='e',x=350,y=300,hp=100,boss=False):return dict(id=id,x=x,y=y,hp=hp,max=100,boss=boss,breed='boss' if boss else 'guard',next=999,cast=None)
    def test_cost_sell_invalid(self):
        self.assertFalse(self.action('build',kind='unknown'));self.assertFalse(self.action('build',kind=[]));self.assertTrue(self.action('build',kind='cannon'));self.assertEqual(self.g['supply'],3);self.assertTrue(self.action('upgrade_tower'));self.assertTrue(self.action('sell_tower'));self.assertEqual(self.g['supply'],3);self.assertFalse(self.action('sell_tower'))
    def test_cannon_area(self):
        self.action('build',kind='cannon');a=self.enemy();b=self.enemy('b',380);c=self.enemy('c',500);self.g['enemies']=[a,b,c];combat.step_towers(self.g,100);self.assertEqual([a['hp'],b['hp'],c['hp']],[80,80,100]);combat.step_towers(self.g,100.1);self.assertEqual(a['hp'],80)
    def test_frost_slow(self):
        self.action('build',kind='frost');e=self.enemy();self.g['enemies']=[e];combat.step_towers(self.g,100);self.assertEqual(e['hp'],93);self.assertAlmostEqual(e['slowUntil'],102.2)
    def test_life_heal_no_revive(self):
        self.action('build',kind='life');self.a['hp']=50;b=self.g['actors']['1'];b.update(x=320,y=300,hp=0);combat.step_towers(self.g,100);self.assertEqual(self.a['hp'],58);self.assertEqual(b['hp'],0)
    def test_boss_phases_shield(self):
        e=self.enemy(hp=60,boss=True);self.g['enemies']=[e];self.assertEqual(combat.boss_stage(self.g,e,100),2);self.assertEqual(len(self.g['enemies']),3);combat.boss_stage(self.g,e,101);self.assertEqual(len(self.g['enemies']),3);combat.hit(self.g,e,20,101);self.assertEqual(e['hp'],54);[v.update(hp=0) for v in self.g['enemies'][1:]];combat.hit(self.g,e,30,102);self.assertEqual(e['hp'],24);self.assertEqual(combat.boss_stage(self.g,e,102),3)
    def test_volley_does_not_instant_hit(self):
        e=self.enemy(boss=True);e['stage']=3;cast={'kind':'volley','dx':0,'dy':1};hp=self.a['hp'];combat.resolve_cast(self.g,e,cast,[self.a],100);self.assertEqual(self.a['hp'],hp);self.assertEqual(len(self.g['shots']),5);self.assertTrue(all(s['enemy'] for s in self.g['shots']));self.assertAlmostEqual(e['next'],101.4)
    def test_first_collision_entry(self):
        s={'x':0,'y':0};self.assertAlmostEqual(combat.segment_hit(s,100,0,{'x':80,'y':0},40),.4);self.assertAlmostEqual(combat.segment_hit(s,100,0,{'x':60,'y':0},10),.5)
if __name__=='__main__':unittest.main()
