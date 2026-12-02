import copy,json,unittest
from pathlib import Path
import collections58 as c, life, exploration, atmosphere, navigation, homecoming
from activities import migrate

class Collections58(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':0,'materials':0,'bridge':1});self.p={'id':0,'name':'A','scene':'home','x':760,'y':495};self.r={'world':self.w,'players':{'a':self.p}};self.t=1000
    def act(self,a,**kw):
        self.t+=1;return c.handle(self.r,self.p,{'action':a,'revision':c.data(self.w)['revision'],**kw},self.t)
    def test_catalog_art_and_points(self):
        for q in c.CATALOG.values():self.assertTrue((Path(__file__).parents[1]/'static/art/v25'/ (q['art']+'.webp')).is_file(),q)
        for _,(s,(x,y),_) in c.POINTS.items():
            if s in navigation.OBSTACLES:self.assertTrue(navigation.walkable(s,x,y))
            elif s=='home':
                import main;self.assertTrue(main.walkable(x,y,self.w))
    def test_migrate_existing_evidence_without_fake_time(self):
        life.flower_data(self.w)['discovered']=['rose'];self.w['interior']=[{'item':'rug','slot':0}];exploration.pet_data(self.w)['finds']={'shell':1};self.assertTrue(c.sync(self.w));d=c.data(self.w)
        self.assertEqual(d['owned']['flower_rose'],{'at':None,'by':None});self.assertTrue(c.look_allowed(self.w,6));self.assertIn('style_rose',d['owned']);self.assertIn('pet_toy',d['owned']);self.assertFalse(c.sync(self.w));self.assertFalse(homecoming.snapshot(self.w,1)['pending'])
        self.w['interior']=[];life.flower_data(self.w)['discovered']=[];self.assertFalse(c.sync(self.w));self.assertIn('furniture_rug',d['owned'])
    def test_remote_and_malformed_rejected(self):
        for key in ('butterfly','stone','flower_rose',[],None):self.assertFalse(self.act('discover',item=key)[0]);self.assertFalse(c.data(self.w)['owned'])
        self.assertFalse(c.look_allowed(self.w,6));self.assertFalse(c.look_allowed(self.w,True));self.assertFalse(c.look_allowed(self.w,-1))
    def test_single_discovery_no_reward_and_partner_note(self):
        self.assertTrue(self.act('discover',item='shell')[0]);self.assertFalse(self.act('discover',item='shell')[0]);self.assertEqual(len(c.data(self.w)['owned']),1);self.assertEqual(self.w['coins'],0);self.assertEqual(len(homecoming.snapshot(self.w,1)['pending']),1);self.assertEqual(len(exploration.data(self.w)['journal']),1)
    def test_display_revision_and_inventory(self):
        self.act('discover',item='shell');self.p['scene']='interior';d=c.data(self.w);self.assertFalse(self.act('display',item='stone',slot=0)[0]);self.assertTrue(self.act('display',item='shell',slot=0)[0]);self.assertFalse(self.act('display',item='shell',slot=1)[0]);self.assertFalse(self.act('display',item=None,slot=0,revision=0)[0]);self.assertTrue(self.act('display',item=None,slot=0)[0]);self.assertIn('shell',d['owned'])
    def test_story_nearby_and_unlock_pair(self):
        self.p['scene']='town';npc=next(n for n in atmosphere.npc_positions(self.t+1) if n['id']=='fisher');self.p.update(x=npc['x'],y=npc['y']);self.assertTrue(self.act('story',item='story_fisher')[0]);self.assertTrue(c.look_allowed(self.w,8));self.assertTrue(c.look_allowed(self.w,9));self.p['scene']='interior';self.assertTrue(self.act('style',item='ocean')[0]);self.assertFalse(self.act('style',item='rose')[0]);self.assertEqual(self.w['coins'],0)
    def test_photo_is_snapshot_and_can_remove(self):
        self.p['scene']='interior';e={'id':'one','spot':'garden','players':[{'id':0,'name':'A','look':0}],'at':1,'title':'纪念'};self.w['dates57']={'album':[e]};self.assertTrue(self.act('photo',item='one')[0]);self.w['dates57']['album'].clear();self.assertEqual(c.data(self.w)['photo']['id'],'one');self.assertTrue(self.act('photo',item=None)[0]);self.assertIsNone(c.data(self.w)['photo'])
    def test_pet_and_busy(self):
        self.p['scene']='interior';life.data(self.w)['pet_affection']=10;c.sync(self.w);self.assertTrue(self.act('pet',item='ocean')[0]);self.assertFalse(self.act('toy',visible=True)[0]);self.r['combat']={'phase':'playing'};self.assertFalse(self.act('pet',item='classic')[0]);self.r.pop('combat');self.assertTrue(self.act('pet',item='classic')[0]);self.assertEqual(c.data(json.loads(json.dumps(self.w)))['pet'],'classic')
