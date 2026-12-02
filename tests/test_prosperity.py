import unittest,json
import prosperity as p, coastfarm
class ProsperityTests(unittest.TestCase):
    def setUp(self):
        self.w={'coins':10,'story_rebirth':{'chapter1':1},'life':{'cooked':1},'bridge':1}
        self.a={'id':0};self.b={'id':1};self.r={'world':self.w,'players':{'a':self.a,'b':self.b}}
    def claim(self,key,person=None):
        return p.handle(self.r,person or self.a,{'action':'claim','target':key},120)[0]
    def test_legacy_readonly_and_level(self):
        before=json.dumps(self.w,sort_keys=True);s=p.snapshot(self.w,120)
        self.assertEqual(before,json.dumps(self.w,sort_keys=True))
        self.assertEqual(s['points'],3);self.assertEqual(s['level'],2)
        self.assertEqual(s['skills'][0][0]['count'],0)
        self.assertTrue(self.claim('arrival'));self.assertFalse(self.claim('arrival',self.b))
        self.assertEqual(self.w['coins'],14)
        self.assertFalse(self.claim('second_chapter'))
        self.r['invite']={'id':'x'};self.assertFalse(self.claim('bridge'))
    def test_bounded_personal_and_shared(self):
        for _ in range(30):p.record(self.w,self.a,'fish')
        self.assertEqual(p.skill_view(self.w,0)[0]['count'],12)
        self.assertEqual(p.skill_view(self.w,0)[0]['level'],5)
        self.assertEqual(p.skill_view(self.w,1)[0]['count'],0)
        self.assertFalse(self.claim('contributors'))
        self.assertTrue(p.record(self.w,self.b,'cook'));self.assertTrue(self.claim('contributors'))
        self.assertFalse(self.claim('contributors',self.b))
        self.w=json.loads(json.dumps(self.w));self.r['world']=self.w
        self.assertEqual(p.snapshot(self.w,120)['skills'][1][2]['count'],1)
    def test_solo_and_batch_sale(self):
        self.w['mode']='solo';p.record(self.w,self.a,'farm');self.assertTrue(self.claim('contributors'))
        self.a.update(scene='coastfarm',x=575,y=405)
        coastfarm.group(self.w,'chicken')['stock']=5
        before=self.w['coins']
        def sell(n):return coastfarm.handle(self.r,self.a,{'action':'sell','target':'chicken','amount':n},120)[0]
        self.assertFalse(sell(True));self.assertFalse(sell(99));self.assertTrue(sell(5));self.assertFalse(sell(5))
        self.assertEqual(self.w['coins'],before+15);self.assertEqual(coastfarm.view_group(self.w,'chicken')['stock'],0)
