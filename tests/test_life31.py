import unittest,tempfile,time,math
from pathlib import Path
from fastapi.testclient import TestClient
import main,life,combat
from activities import migrate

class LifeTests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':100,'materials':20,'plants':[],'pet':2,'bridge':1,'furniture':[],'pet_name':'豆豆'})
        self.a={'id':0,'name':'A','x':360,'y':245};self.b={'id':1,'name':'B','x':390,'y':245}
        self.r={'world':self.w,'players':{'a':self.a,'b':self.b},'race':None,'activity':None,'bond':None};self.t=100
    def act(self,p,a,**kw):
        self.t+=1;return life.handle(self.r,p,{'action':a,**kw},self.t)
    def inside(self):
        self.act(self.a,'enter');self.act(self.b,'enter')
    def test_migration_and_scene_isolation(self):
        self.assertEqual(life.data(self.w)['pet_name'],'豆豆');self.assertEqual(self.w['pet'],2)
        self.a['x']=800;self.assertIn('门口',self.act(self.a,'enter'));self.a['x']=360
        self.act(self.a,'enter');self.assertEqual(life.scene(self.a),'interior');self.assertEqual(life.scene(self.b),'home')
        self.assertFalse(combat.start(self.r,'dungeon',self.t));self.act(self.a,'exit');self.assertEqual(life.scene(self.a),'home')
    def test_furniture_position_and_refund(self):
        self.inside();self.a.update(x=600,y=385);self.b.update(x=600,y=430)
        self.assertIn('让开',self.act(self.a,'place',slot=7,item='hearth'));self.b.update(x=850,y=500)
        self.act(self.a,'place',slot=7,item='hearth');self.assertEqual(self.w['coins'],88);self.assertEqual(self.w['materials'],17)
        self.assertFalse(life.walkable(self.w,600,430));self.assertTrue(life.walkable(self.w,650,430))
        self.act(self.a,'place',slot=7,item='hearth');self.assertEqual(self.w['coins'],88)
        self.a.update(x=640,y=390);self.act(self.a,'move',source=7,slot=4);self.assertEqual(self.w['interior'][0]['slot'],4);self.assertTrue(life.walkable(self.w,600,430))
        self.act(self.a,'remove',slot=4);self.assertEqual(self.w['coins'],100);self.assertEqual(self.w['materials'],20)
    def test_meal_once(self):
        self.inside();self.a.update(x=805,y=240);d=life.data(self.w);d.update(fish=1,herbs=1)
        self.act(self.a,'cook',recipe='fish_stew');self.assertEqual(d['fish'],0);self.assertEqual(d['meals']['hearty'],1)
        self.act(self.a,'cook',recipe='fish_stew');self.assertEqual(d['meals']['hearty'],1)
        self.act(self.a,'meal',meal='hearty');self.assertEqual(d['meals']['hearty'],0)
        self.a.update(x=600,y=505);self.act(self.a,'exit');self.act(self.b,'exit')
        self.assertTrue(combat.start(self.r,'dungeon',self.t));self.assertEqual(self.r['combat']['actors']['0']['max'],142);self.assertEqual(self.r['combat']['actors']['1']['max'],117);self.assertNotIn('next_meal',d)
        self.r['combat']=None;combat.start(self.r,'dungeon',self.t);self.assertEqual(self.r['combat']['actors']['0']['max'],130)
    def test_pet_and_shop(self):
        self.a.update(x=780,y=260);self.act(self.a,'buy_ingredients');self.assertEqual(self.w['life']['herbs'],1);self.w['life']['fish']=1;self.act(self.a,'sell_fish');self.assertEqual(self.w['coins'],100)
        self.a.update(x=360,y=245);self.inside();self.a.update(x=480,y=475);self.act(self.a,'pet_name',name='团团');self.act(self.a,'pet');self.act(self.a,'pet');self.assertEqual(self.w['life']['pet_affection'],1);self.assertEqual(self.w['pet_name'],'团团')
        self.t+=10000;self.assertEqual(self.w['life']['pet_affection'],1)
    def test_ride_invite_and_scene_restriction(self):
        self.a.update(x=330,y=310);self.b.update(x=395,y=310)
        main.new_invite(self.r,self.a,'ride',self.t);inv=self.r['invite'];main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv['id']},self.t+1)
        self.assertEqual(self.r['bond']['mode'],'ride');self.assertEqual(self.b['x'],374)
        self.a.update(scene='interior');self.r['bond']=None;self.assertIn('靠近',main.new_invite(self.r,self.b,'ride',self.t+2));self.assertFalse(self.r['invite'])
    def test_websocket_sync_and_save(self):
        with tempfile.TemporaryDirectory() as d:
            main.DB=Path(d)/'world.db';main.rooms.clear()
            with TestClient(main.app) as c:
                with c.websocket_connect('/ws/LIFE31') as a:
                    a.send_json({'token':'a'*32});a.receive_json();a.receive_json()
                    with c.websocket_connect('/ws/LIFE31') as b:
                        b.send_json({'token':'b'*32});b.receive_json();b.receive_json();a.receive_json();r=main.rooms['LIFE31'];r['world'].update(coins=20,materials=5)
                        pa=r['players']['a'*32];pa.update(x=360,y=245)
                        a.send_json({'type':'life','action':'enter'});s=a.receive_json();self.assertEqual(s['players'][0]['scene'],'interior');self.assertEqual(b.receive_json()['players'][1]['scene'],'home')
                        pa.update(x=600,y=385,life_at=0);a.send_json({'type':'life','action':'place','slot':7,'item':'sofa'});self.assertEqual(a.receive_json()['world']['interior'],[{'slot':7,'item':'sofa'}]);self.assertEqual(b.receive_json()['world']['coins'],17)
                        self.assertEqual(main.load('LIFE31')['interior'][0]['item'],'sofa');self.assertEqual(main.load('LIFE31')['life']['pet_affection'],0)
                    a.receive_json()
