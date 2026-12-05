import unittest
import main, dates57 as d, exploration
from activities import migrate

class DateTests(unittest.TestCase):
    def setUp(self):
        self.a={'id':0,'name':'A','look':0,'x':543,'y':295,'scene':'home'}
        self.b={'id':1,'name':'B','look':5,'x':587,'y':295,'scene':'home'}
        self.r={'players':{'a':self.a,'b':self.b},'world':migrate({'bridge':0,'coins':0,'plants':[],'furniture':[]})}
    def put(self,key):
        s=d.SPOTS[key];x,y=s['point'];self.a.update(scene=s['scene'],x=x-22,y=y);self.b.update(scene=s['scene'],x=x+22,y=y)
    def invite(self,key='garden'):
        self.assertEqual(main.invite_action(self.r,self.a,{'type':'date_invite','spot':key},1000),'已发出邀请');self.assertIsNone(self.r.get('date57'));return self.r['invite']['id']
    def accept(self,key='garden'):
        inv=self.invite(key);self.assertEqual(main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv},1001),'双方确认成功');return self.r['date57']['id']
    def test_all_five_safe_locations(self):
        self.r['world']['unlocked'].append('mountain')
        for k in d.SPOTS:
            self.put(k);self.assertIsNotNone(d.seats(self.r,k,main.walkable));self.assertIsNone(d.start(self.r,k,1000,main.walkable));self.assertTrue(d.active(self.r));d.stop(self.r)
    def test_distance_and_unlock(self):
        self.b['x']=1000;self.assertIsNone(d.seats(self.r,'garden',main.walkable));self.put('stars');self.assertIsNone(d.seats(self.r,'stars',main.walkable));self.assertIsNone(d.seats(self.r,[],main.walkable))
    def test_consent_and_recheck(self):
        inv=self.invite();self.assertIsNone(main.invite_action(self.r,self.a,{'type':'invite_accept','id':inv},1001));self.b['scene']='forest';self.assertIn('到达',main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv},1001));self.assertFalse(self.r.get('date57'))
    def test_reject_and_expire(self):
        inv=self.invite();main.invite_action(self.r,self.b,{'type':'invite_reject','id':inv},1001);self.assertFalse(self.r.get('date57'));inv=self.invite();self.assertIsNone(main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv},1020));self.assertFalse(self.r.get('date57'))
    def test_seats_and_busy(self):
        self.r['bond']={'mode':'hand'};self.assertIsNone(d.seats(self.r,'garden',main.walkable));self.r['bond']=None;self.accept();self.assertNotEqual(self.a['x'],self.b['x']);self.assertIn('约会',main.new_invite(self.r,self.a,'hug',1002))
    def test_memory_once_and_no_reward(self):
        id=self.accept();self.assertIn('坐',d.handle(self.r,self.a,{'action':'save','id':id},1002));self.assertIn('收藏',d.handle(self.r,self.b,{'action':'save','id':id},1010));d.handle(self.r,self.a,{'action':'save','id':id},1011);album=d.data(self.r['world'])['album'];self.assertEqual(len(album),1);self.assertEqual(album[0]['players'][1]['look'],5);self.assertEqual(album[0]['islandSeason'],d.atmosphere.clock(1010)['season']);self.assertEqual(len(exploration.data(self.r['world'])['journal']),1);self.assertEqual(self.r['world']['coins'],0)
    def test_movement_scene_disconnect_cleanup(self):
        self.accept();self.a['x']+=7;self.assertIsNone(d.active(self.r));self.put('garden');self.accept();self.b['scene']='forest';self.assertIsNone(d.active(self.r));self.put('garden');self.accept();del self.r['players']['b'];self.assertIsNone(d.active(self.r))
    def test_event_and_wrong_id(self):
        id=self.accept();self.assertIsNone(d.moment(self.r,self.r['date57'],1007));self.assertTrue(d.moment(self.r,self.r['date57'],1010));self.assertIn('没有',d.handle(self.r,self.a,{'action':'stop','id':'bad'},1010));self.assertTrue(self.r.get('date57'));d.handle(self.r,self.b,{'action':'stop','id':id},1010);self.assertFalse(self.r.get('date57'))

    def test_rain_umbrella_during_date(self):
        from unittest.mock import patch
        import atmosphere
        self.accept()
        with patch.object(atmosphere,'clock',return_value={'weather':'rain','phase':'day'}):
            for p in (self.a,self.b):atmosphere.handle(self.r,p,{'action':'umbrella'},1010,main.walkable)
            atmosphere.step(self.r,1011,main.walkable)
            self.assertTrue(self.a['umbrella'] and self.b['umbrella']);self.assertTrue(d.active(self.r))
