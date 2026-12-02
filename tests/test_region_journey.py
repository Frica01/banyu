import json,unittest
import region_journey as r, atmosphere, coastfarm, story_rebirth
class RegionTests(unittest.TestCase):
    def setUp(self):
        self.w={'coins':0,'materials':3,'life':{'herbs':2,'fish':1},'navigation':{'0':['home','town'],'1':['home','coastfarm']},'unlocked':['mountain'],'coastfarm':{'animals':{'chicken':{'stock':2}},'found':['shell','light','meadow']}}
        self.p={'id':0,'scene':'home','x':360,'y':310};self.q=dict(self.p,id=1);self.room={'world':self.w,'players':{'a':self.p,'b':self.q}}
    def act(self,action,key,p=None,t=120):
        return r.handle(self.room,p or self.p,{'action':action,'target':key},t)[0]
    def near(self,key,p=None,t=120):
        n=next(q for q in atmosphere.npc_positions(t) if q['id']==key)
        (p or self.p).update(scene=n['scene'],x=n['x'],y=n['y'])
    def test_readonly_reward_and_chapter(self):
        before=json.dumps(self.w,sort_keys=True);s=r.snapshot(self.w);self.assertEqual(before,json.dumps(self.w,sort_keys=True))
        self.assertEqual(next(q for q in s['regions'] if q['id']=='coastfarm')['done'],4)
        self.assertTrue(self.act('region_claim','coastfarm'));self.assertFalse(self.act('region_claim','coastfarm',self.q))
        self.assertEqual(self.w['coins'],9);self.assertFalse(self.act('region_claim','forest'))
        self.assertFalse(self.act('chapter_claim','lighthouse'))
        self.w['story_rebirth']={'chapter1':len(story_rebirth.STEPS)}
        self.assertTrue(self.act('chapter_claim','lighthouse'));self.assertFalse(self.act('chapter_claim','lighthouse',self.q))
        self.assertFalse(self.act('chapter_claim','forest_letter'))
        self.near('vendor');self.assertTrue(self.act('hear','vendor'));self.assertTrue(self.act('chapter_claim','market'))
        self.w=json.loads(json.dumps(self.w));self.room['world']=self.w
        self.assertEqual(r.snapshot(self.w)['chapter']['done'],2)
    def test_resident_orders_authoritative_shared(self):
        self.assertFalse(self.act('hear','vendor'));self.near('vendor');self.near('vendor',self.q)
        self.assertFalse(self.act('accept','vendor'));self.assertTrue(self.act('hear','vendor'));self.assertFalse(self.act('hear','vendor',self.q))
        self.assertTrue(self.act('accept','vendor'));self.assertFalse(self.act('complete','smith'))
        self.assertTrue(self.act('complete','vendor',self.q));self.assertEqual(coastfarm.view_group(self.w,'chicken')['stock'],0)
        self.assertFalse(self.act('complete','vendor'));self.assertEqual(self.w['coins'],9)
        self.near('walker');self.assertTrue(self.act('hear','walker'));self.assertTrue(self.act('accept','walker'))
        self.assertFalse(self.act('complete','walker'));self.w['ecology48']={'gathered':{'forest_herb':120}}
        self.assertTrue(self.act('complete','walker'));self.assertEqual(self.w['coins'],16)
        self.room['invite']={'id':'x'};self.assertFalse(self.act('region_claim','coastfarm'))
