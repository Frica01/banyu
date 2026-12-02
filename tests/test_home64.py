import unittest
from fastapi.testclient import TestClient
import dates57 as d, main, collections58, memories60
from activities import migrate

class HomeMoments(unittest.TestCase):
    def setUp(self):
        self.a={'id':0,'name':'A','look':0,'scene':'interior','x':578,'y':415}
        self.b={'id':1,'name':'B','look':1,'scene':'interior','x':622,'y':415}
        self.w=migrate({'mode':'solo','coins':9,'materials':3,'interior':[]})
        self.r={'world':self.w,'players':{'a':self.a}}
    def start(self,key):
        x,y=d.SPOTS[key]['point'];self.a.update(x=x-22,y=y);self.b.update(x=x+22,y=y)
        self.assertIsNone(d.start(self.r,key,1000,main.walkable));return self.r['date57']
    def act(self,action,t,**kw):return d.handle(self.r,self.a,{'id':self.r['date57']['id'],'action':action,**kw},t)
    def test_cinema_styles_and_immutable_card(self):
        a=self.start('cinema');self.assertEqual(a['effect']['style'],'ocean');self.assertIn('稍后',self.act('effect',1000.1,style='forest'));self.assertIn('未知',self.act('effect',1001,style='rabbit'));self.assertIn('选择',self.act('effect',1001,style='stars'));self.assertIn('收藏',self.act('save',1003));self.act('effect',1004,style='forest');self.act('save',1006);cards=d.data(self.w)['album'];self.assertEqual(len(cards),1);self.assertEqual(cards[0]['effect']['style'],'stars');self.assertEqual(len(cards[0]['players']),1)
    def test_dinner_no_pantry_or_economy_mutation(self):
        self.w['life']={'fish':2,'herbs':3};self.start('dinner');self.act('effect',1001,style='garden');self.act('save',1003);self.assertEqual((self.w['coins'],self.w['materials'],self.w['life']), (9,3,{'fish':2,'herbs':3}));collections58.sync(self.w);self.assertIn('date_dinner',collections58.data(self.w)['owned']);self.assertEqual(memories60.data(self.w)['timeline'][0]['card']['effect']['style'],'garden')
    def test_duo_consent_and_stop(self):
        self.w['mode']='duo';self.r['players']['b']=self.b
        self.assertIn('邀请',main.invite_action(self.r,self.a,{'type':'date_invite','spot':'cinema'},1000));inv=self.r['invite'];self.assertFalse(self.r.get('date57'));main.invite_action(self.r,self.a,{'type':'invite_accept','id':inv['id']},1001);self.assertFalse(self.r.get('date57'));main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv['id']},1001);a=self.r['date57'];self.assertIn('选择',d.handle(self.r,self.b,{'id':a['id'],'action':'effect','style':'forest'},1002));self.assertEqual(d.snapshot(self.r,1003,main.walkable)['active']['effect']['style'],'forest');self.b['x']+=8;self.assertIsNone(d.active(self.r));self.assertFalse(d.data(self.w)['album'])
    def test_collision_and_remote_start(self):
        self.a['scene']='home';self.assertIsNone(d.seats(self.r,'cinema',main.walkable));self.a.update(scene='interior',x=578,y=415);self.w['interior']=[{'item':'table','slot':0,'pos':[600,415]}];self.assertIsNone(d.seats(self.r,'cinema',main.walkable))
    def test_static_art_cache_and_revalidation(self):
        c=TestClient(main.app);p='/art/v25/rc1-fish.webp';a=c.get(p);self.assertEqual(a.status_code,200);self.assertEqual(a.headers['cache-control'],'public, max-age=3600');b=c.get(p,headers={'If-None-Match':a.headers['etag']});self.assertEqual(b.status_code,304);self.assertEqual(b.headers['cache-control'],a.headers['cache-control']);self.assertNotIn('max-age=3600',c.get('/index.html').headers.get('cache-control',''));self.assertEqual(c.get('/art/does-not-exist.webp').status_code,404)
