import unittest,json
import life
from activities import migrate
class Garden55(unittest.TestCase):
 def setUp(self):
  self.w=migrate({'coins':0,'materials':0,'bridge':1});self.a={'id':0,'name':'A','scene':'home','x':570,'y':270};self.b={'id':1,'name':'B','scene':'home','x':570,'y':270};self.r={'world':self.w,'players':{'a':self.a,'b':self.b}};self.t=100
 def act(self,a,who=None,**kw):
  self.t+=1;return life.handle(self.r,who or self.a,dict(action=a,**kw),self.t)
 def test_real_time_and_legacy(self):
  self.w['home44']={'flowers':{'0':{'kind':'rose','ready':1}}};self.assertIn('采摘',self.act('flower_harvest',self.b,bed=0));self.act('flower_plant',bed=0,flower='tulip');f=life.home_data(self.w)['flowers']['0'];self.assertEqual(f['ready'],self.t+900);self.assertIn('还没有',self.act('flower_harvest',bed=0));self.r['world']=self.w=json.loads(json.dumps(self.w));self.t=f['ready']+999999;self.act('flower_harvest',self.b,bed=0);self.assertEqual(life.flower_data(self.w)['stems'],{'rose':2,'tulip':2});self.assertIn('还没有',self.act('flower_harvest',bed=0))
 def test_cross(self):
  d=life.flower_data(self.w);self.assertIn('先培育',self.act('flower_plant',bed=0,flower='blush'));d['stems']={'rose':2,'tulip':2};self.act('flower_cross',flower='blush');self.assertEqual(d['stems'],{'rose':1,'tulip':1});self.assertIn('已解锁',self.act('flower_cross',self.b,flower='blush'));self.act('flower_plant',bed=0,flower='blush');self.assertEqual(life.home_data(self.w)['flowers']['0']['ready'],self.t+86400)
 def test_bouquet_show_store_and_send(self):
  d=life.flower_data(self.w);d['stems']={'rose':2,'tulip':2};self.act('flower_craft',flower='rose');self.act('flower_craft',flower='tulip');self.assertIn('进入小屋',self.act('flower_show',flower='rose'));self.a['scene']='interior';self.act('flower_show',flower='rose');self.act('flower_show',flower='tulip');self.assertEqual(d['bouquets']['rose'],1);self.assertEqual(d['display'],'tulip');self.act('flower_show',flower=None);self.assertIsNone(d['display']);self.act('flower_gift',flower='rose');self.assertEqual(d['bouquets']['rose'],0);self.assertEqual(self.w['mail42'][0]['to'],1);self.assertIn('玫瑰',self.w['mail42'][0]['text']);self.assertIn('先制作',self.act('flower_gift',flower='rose'));self.assertEqual(self.w['coins'],0)
 def test_full_mailbox_no_loss(self):
  d=life.flower_data(self.w);d['bouquets']={'rose':1};self.w['mail42']=[{'read':False} for _ in range(60)];self.assertIn('信箱已满',self.act('flower_gift',flower='rose'));self.assertEqual(d['bouquets']['rose'],1)
 def test_invalid_and_location(self):
  self.assertIn('有效',self.act('flower_cross',flower=[]));self.assertIn('有效',self.act('flower_harvest',bed=True));self.a['x']=300;self.assertIn('靠近',self.act('flower_craft',flower='rose'));self.a['x']=570;self.r['invite']={'id':'a'};self.assertIn('结束',self.act('flower_plant',bed=0,flower='rose'))
 def test_capacity(self):
  d=life.flower_data(self.w);d['stems']={'rose':98};life.home_data(self.w)['flowers']['0']={'kind':'rose','ready':0};self.assertIn('已满',self.act('flower_harvest',bed=0));self.assertIn('0',life.home_data(self.w)['flowers']);d['bouquets']['rose']=99;self.assertIn('已满',self.act('flower_craft',flower='rose'));self.assertEqual(d['stems']['rose'],98)
