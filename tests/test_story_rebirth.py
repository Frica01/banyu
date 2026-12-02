import unittest
import json
from activities import migrate
import story_rebirth as s

class StoryRebirthTests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':0,'materials':0,'plants':[],'furniture':[]})
        self.p={'id':0,'scene':'home','x':360,'y':310}
        self.q={'id':1,'scene':'home','x':390,'y':310}
        self.r={'world':self.w,'players':{'a':self.p,'b':self.q}}
    def claim(self,key,p=None):
        return s.handle(self.r,p or self.p,{'action':'claim','step':key})[0]
    def test_order_authority_and_persistence(self):
        self.assertFalse(self.claim('fish'))
        self.p['x']=900
        self.assertFalse(self.claim('arrival'))
        self.p['x']=360
        self.assertTrue(self.claim('arrival'))
        coins=self.w['coins']
        self.assertFalse(self.claim('arrival',self.q))
        self.assertEqual(self.w['coins'],coins)
        self.assertFalse(self.claim('fish'))
        self.w.setdefault('life',{})['fish']=1
        self.assertTrue(self.claim('fish',self.q))
        self.w=json.loads(json.dumps(self.w));self.r['world']=self.w
        self.assertEqual(s.snapshot(self.r,0)['done'],2)
        self.assertFalse(self.claim('fisher'))
        self.w['ecology48']={'quests':{'fisher':'done'}}
        self.assertTrue(self.claim('fisher'))
        self.w.setdefault('discoveries',[]).append('森林古道地图')
        self.assertTrue(self.claim('forest'))
        self.w['secrets41']={'found':['clue','falls']}
        self.assertTrue(self.claim('clue'));self.assertTrue(self.claim('falls'))
        self.assertIsNone(s.snapshot(self.r,0)['current'])
        self.assertFalse(self.claim('falls'))
    def test_busy_and_old_save_read_only(self):
        before=json.dumps(self.w,sort_keys=True)
        self.assertTrue(s.snapshot(self.r,0)['ready'])
        self.assertEqual(before,json.dumps(self.w,sort_keys=True))
        self.r['invite']={'id':'x'}
        self.assertFalse(self.claim('arrival'))
        self.assertNotIn('story_rebirth',self.w)

    def test_empty_player_projection_is_read_only(self):
        before=json.dumps(self.w,sort_keys=True)
        result=s.snapshot({'world':self.w},0)
        self.assertFalse(result['ready'])
        self.assertEqual(result['done'],0)
        self.assertEqual(before,json.dumps(self.w,sort_keys=True))

    def test_caught_fish_remains_a_story_fact_after_sale(self):
        self.assertTrue(self.claim('arrival'))
        self.w['life']={'fish':0};self.w['collection58']={'owned':{'lakefish':{'at':120,'by':0}}}
        self.assertTrue(self.claim('fish'))
