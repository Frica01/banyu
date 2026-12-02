import unittest
from copy import deepcopy
import main, dates57 as d, collections58 as c, memories60 as mem, exploration, homecoming
from activities import migrate

class SoloOutingTests(unittest.TestCase):
    def setUp(self):
        self.p={'id':0,'name':'旅人','look':3,'scene':'home','x':543,'y':295}
        self.w=migrate({'mode':'solo','bridge':1,'coins':7,'materials':2,'plants':[],'furniture':[]})
        self.r={'world':self.w,'players':{'a':self.p}}
    def put(self,key):
        s=d.SPOTS[key];x,y=s['point'];self.p.update(scene=s['scene'],x=x-22,y=y)
    def start(self,key='garden',t=1000):
        self.put(key);self.assertEqual(main.invite_action(self.r,self.p,{'type':'date_invite','spot':key},t),'开始独自赏景');self.assertFalse(self.r.get('invite'));return self.r['date57']['id']
    def test_five_safe_solo_spots(self):
        self.w['unlocked'].append('mountain')
        for key in d.SPOTS:
            self.start(key);self.assertEqual(len(d.active(self.r)['seats']),1);d.stop(self.r)
    def test_locked_far_busy_and_malformed(self):
        self.put('stars');self.assertIsNone(d.seats(self.r,'stars',main.walkable));self.put('garden');self.p['x']=1000;self.assertIsNone(d.seats(self.r,'garden',main.walkable));self.put('garden');self.r['invite']={'kind':'hug'};self.assertIsNone(d.seats(self.r,'garden',main.walkable));self.r.pop('invite');self.assertIsNone(d.seats(self.r,[],main.walkable))
    def test_save_once_real_card_collection_and_memory(self):
        key=self.start();self.assertIn('先坐',d.handle(self.r,self.p,{'action':'save','id':key},1001));self.assertIn('没有',d.handle(self.r,self.p,{'action':'save','id':'fake'},1010));self.assertIn('个人',d.handle(self.r,self.p,{'action':'save','id':key},1010));d.handle(self.r,self.p,{'action':'save','id':key},1011)
        entry=d.data(self.w)['album'][0];self.assertEqual(entry['players'],[{'id':0,'name':'旅人','look':3}]);self.assertTrue(entry['solo']);self.assertEqual(len(d.data(self.w)['album']),1);self.assertEqual(len(exploration.data(self.w)['journal']),1);self.assertEqual(len(mem.data(self.w)['timeline']),1);self.assertEqual(mem.data(self.w)['timeline'][0]['card'],entry);self.assertTrue(c.sync(self.w,1010,self.p));self.assertIn('date_garden',c.data(self.w)['owned']);self.assertEqual((self.w['coins'],self.w['materials']),(7,2));self.assertFalse(homecoming.data(self.w)['pending'].get('1'))
        d.stop(self.r);self.p['scene']='interior';self.assertTrue(c.handle(self.r,self.p,{'action':'photo','item':key,'revision':c.data(self.w)['revision']},1012)[0]);self.assertEqual(c.data(self.w)['photo'],entry)
    def test_movement_cancel_and_duo_not_downgraded(self):
        self.start();self.p['x']+=7;self.assertIsNone(d.active(self.r));self.assertFalse(d.data(self.w)['album']);self.start();del self.r['players']['a'];self.assertIsNone(d.active(self.r));self.r['players']['a']=self.p;self.w['mode']='duo';self.put('garden');self.assertIsNone(d.seats(self.r,'garden',main.walkable))
    def test_catalog_mode_projection_and_legacy_compatibility(self):
        original=deepcopy(c.CATALOG);solo={q['id']:q for q in c.snapshot(self.r,1000)['catalog']};self.assertEqual(solo['date_fishing']['art'],'v57-base-fishing');self.assertEqual(solo['date_fishing']['outing'],'fishing');self.assertNotIn('共同',solo['island_fern']['source']);self.assertEqual(len(solo),len(original));self.w['mode']='duo';duo={q['id']:q for q in c.snapshot(self.r,1000)['catalog']};self.assertNotIn('outing',duo['date_fishing']);self.assertEqual(c.CATALOG,original)
    def test_full_catalog_sources_reachable(self):
        # Every former duo date collection can now be earned through an actual solo outing.
        self.w['unlocked'].append('mountain')
        for i,spot in enumerate(d.SPOTS):
            t=1000+i*20;key=self.start(spot,t)
            if spot=='fireworks':d.handle(self.r,self.p,{'action':'effect','id':key,'style':'gold'},t+1)
            d.handle(self.r,self.p,{'action':'save','id':key},t+10);d.stop(self.r)
        c.sync(self.w);self.assertTrue(all('date_'+k in c.data(self.w)['owned'] for k in d.SPOTS))
    def test_solo_tree_and_no_phantom_partner(self):
        import life, companionship, together59
        self.p.update(x=570,y=200)
        self.assertIn('我的纪念树已种下',life.home_action(self.r,self.p,{'action':'tree_plant'},1000));tree=life.home_data(self.w)['tree'];self.assertEqual(tree['contributors'],[0]);self.assertEqual(tree['planted_at'],1000);self.assertIn('提前60秒',life.home_action(self.r,self.p,{'action':'tree_water'},1001));self.assertEqual(tree['watered_by'],[0]);self.assertIn('时光信箱',companionship.mail(self.r,self.p,{'action':'send','text':'hello'},1002));self.assertFalse(together59.handle(self.r,self.p,{'action':'note','text':'hello'},1002)[0]);self.assertFalse(homecoming.handle(self.r,self.p,{'action':'leave','kind':'note','text':'hello'},1002)[0])
