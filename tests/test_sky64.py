import unittest
import dates57 as d, main, collections58 as c, memories60
from activities import migrate

class SkyTests(unittest.TestCase):
    def setUp(self):
        self.a={'id':0,'name':'A','look':0};self.b={'id':1,'name':'B','look':1}
        self.w=migrate({'mode':'solo','bridge':1,'coins':7});self.r={'world':self.w,'players':{'a':self.a}}
    def put(self,key):
        s=d.SPOTS[key];x,y=s['point'];self.a.update(scene=s['scene'],x=x-22,y=y);self.b.update(scene=s['scene'],x=x+22,y=y)
    def start(self,key):
        self.put(key);self.assertIsNone(d.start(self.r,key,1000,main.walkable));return self.r['date57']
    def act(self,action,t,**kw):return d.handle(self.r,self.a,{'id':self.r['date57']['id'],'action':action,**kw},t)
    def test_fireworks_explicit_launch_cooldown_and_save(self):
        v=self.start('fireworks');self.assertIn('先点亮',self.act('save',1003));self.assertIn('点亮',self.act('effect',1004,style='rose'));self.assertIn('稍后',self.act('effect',1005,style='gold'));self.assertEqual(v['effect'],{'style':'rose','at':1004});self.assertIn('先点亮',self.act('save',1005));self.assertIn('收藏',self.act('save',1006));card=d.data(self.w)['album'][0];self.assertEqual(card['effect']['style'],'rose');self.assertEqual(card['moment'],'蔷薇爱心点亮了天空');self.act('effect',1012,style='blue');self.act('save',1014);self.assertEqual(len(d.data(self.w)['album']),1);self.assertEqual(card['effect']['style'],'rose');self.assertEqual(self.w['coins'],7)
    def test_kite_all_styles(self):
        v=self.start('kite');self.assertEqual(v['effect']['style'],'butterfly')
        for i,style in enumerate(('star','heart','rabbit')):self.assertIn('换上',self.act('effect',1001+i,style=style))
        self.assertIn('收藏',self.act('save',1005));self.assertEqual(d.data(self.w)['album'][0]['effect']['style'],'rabbit')
    def test_invalid_effect_and_session(self):
        v=self.start('fireworks');self.assertIn('未知',self.act('effect',1002,style=[]));self.assertIn('未知',self.act('effect',1002,style='rabbit'));self.assertNotIn('effect',v);self.assertIn('没有',d.handle(self.r,self.b,{'id':v['id'],'action':'effect','style':'gold'},1003));self.assertIn('没有',d.handle(self.r,self.a,{'id':'bad','action':'effect','style':'gold'},1003))
    def test_duo_consent_and_shared_effect(self):
        self.w['mode']='duo';self.r['players']['b']=self.b;self.put('fireworks');self.assertIn('邀请',main.invite_action(self.r,self.a,{'type':'date_invite','spot':'fireworks'},1000));inv=self.r['invite'];main.invite_action(self.r,self.a,{'type':'invite_accept','id':inv['id']},1001);self.assertFalse(self.r.get('date57'));self.assertIn('确认',main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv['id']},1001));v=self.r['date57'];self.assertIn('点亮',d.handle(self.r,self.b,{'id':v['id'],'action':'effect','style':'blue'},1003));self.assertEqual(d.snapshot(self.r,1004,main.walkable)['active']['effect']['style'],'blue');self.act('save',1005);self.assertEqual(len(d.data(self.w)['album'][0]['players']),2)
    def test_exit_and_no_reward_without_save(self):
        v=self.start('fireworks');self.act('effect',1002,style='gold');self.a['x']+=8;self.assertIsNone(d.active(self.r));self.assertFalse(d.data(self.w)['album']);self.assertEqual(self.w['coins'],7)
    def test_catalog_and_timeline(self):
        self.start('kite');self.act('save',1003);c.sync(self.w);self.assertIn('date_kite',c.data(self.w)['owned']);self.assertEqual(next(v for v in c.snapshot(self.r,1003)['catalog'] if v['id']=='date_fireworks')['art'],'v57-base-sunset');self.assertEqual(memories60.data(self.w)['timeline'][0]['card']['effect']['style'],'butterfly')
