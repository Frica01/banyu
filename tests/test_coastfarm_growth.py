import unittest,json
import coastfarm as f
class GrowthTests(unittest.TestCase):
    def setUp(self):
        self.w={'coins':100,'life':{'herbs':3,'meals':{}},'coastfarm':{'animals':{'chicken':{'stock':10,'ready_at':42,'cycles':7},'duck':{'stock':10,'ready_at':0,'cycles':3},'fish':{'stock':10,'ready_at':0,'cycles':0}},'found':['shell']}}
        self.p={'id':0,'scene':f.SCENE,'x':350,'y':320};self.q={'id':1,'scene':f.SCENE,'x':350,'y':320};self.r={'world':self.w,'players':{'a':self.p,'b':self.q}}
    def act(self,key,action,t=100,p=None):
        return f.handle(self.r,p or self.p,{'target':key,'action':action},t)[0]
    def test_legacy_readonly_and_shared_growth(self):
        before=json.dumps(self.w,sort_keys=True);s=f.snapshot(self.w,100)
        self.assertEqual(before,json.dumps(self.w,sort_keys=True))
        self.assertEqual(s['animals']['chicken']['stock'],10);self.assertEqual(s['animals']['chicken']['cycles'],7)
        self.assertEqual(s['animals']['chicken']['ready_at'],42)
        self.assertEqual(sum(x['found'] for x in s['catalogue']),4)
        self.assertFalse(self.act('chicken','breed'))
        self.assertTrue(self.act('chicken','expand'));self.assertEqual(self.w['coins'],88)
        self.assertTrue(self.act('chicken','breed'));self.assertTrue(self.act('chicken','breed',101,self.q))
        self.assertFalse(self.act('chicken','breed',102))
        self.assertEqual(f.snapshot(self.w,102)['animals']['chicken']['adults'],2)
        self.assertTrue(self.act('chicken','expand',103));self.assertTrue(self.act('chicken','breed',104))
        self.assertFalse(self.act('chicken','expand',105))
        self.w=json.loads(json.dumps(self.w));self.r['world']=self.w
        s=f.snapshot(self.w,284)
        self.assertEqual(s['animals']['chicken']['adults'],5)
        self.assertTrue(next(x for x in s['catalogue'] if x['id']=='chicken-gold')['found'])
        self.assertEqual(s['animals']['chicken']['stock'],4)
        self.assertTrue(self.act('chicken','collect',285));self.assertEqual(f.snapshot(self.w,285)['animals']['chicken']['stock'],6)
        self.assertFalse(self.act('chicken','collect',286,self.q))
    def test_board_trade_order_cook_and_authority(self):
        self.assertFalse(self.act('chicken','sell'))
        self.p.update(x=575,y=405);self.q.update(x=575,y=405)
        self.assertTrue(self.act('chicken','sell'));self.assertEqual(self.w['coins'],103)
        self.assertFalse(self.act('chicken','order_complete'))
        self.assertTrue(self.act('chicken','order_accept'));self.assertFalse(self.act('chicken','order_accept',101,self.q))
        self.assertTrue(self.act('chicken','order_complete',102,self.q));self.assertFalse(self.act('chicken','order_complete',103))
        self.assertEqual(self.w['coins'],115);self.assertEqual(f.view_group(self.w,'chicken')['stock'],6)
        self.assertTrue(f.cook(self.w,'farm_egg').startswith('完成'))
        self.assertEqual(self.w['life']['meals']['fresh'],1);self.assertEqual(self.w['life']['herbs'],2)
        self.assertEqual(f.view_group(self.w,'chicken')['stock'],5)
        self.r['invite']={'id':'x'};self.assertFalse(self.act('chicken','sell',104))
        self.r.pop('invite');self.w['life']['herbs']=0
        self.assertEqual(f.cook(self.w,'farm_egg'),'食材不足')
        self.assertEqual(f.view_group(self.w,'chicken')['stock'],5)
