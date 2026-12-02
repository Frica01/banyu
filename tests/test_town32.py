import unittest,tempfile,time
from pathlib import Path
from fastapi.testclient import TestClient
import town,main,adventure,life
from activities import migrate

class TownTests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':100,'materials':20,'plants':[],'pet':0,'bridge':1,'furniture':[]});self.a={'id':0,'name':'A','x':910,'y':335,'scene':'home'};self.b={'id':1,'name':'B','x':910,'y':335,'scene':'home'};self.r={'world':self.w,'players':{'a':self.a,'b':self.b},'race':None,'activity':None,'bond':None};self.t=100
    def act(self,p,a,**kw):self.t+=1;return town.handle(self.r,p,{'action':a,**kw},self.t)
    def enter(self):self.act(self.a,'enter');self.act(self.b,'enter')
    def test_scene_and_collision(self):
        self.a['x']=330;self.assertIn('路口',self.act(self.a,'enter'));self.a['x']=910;self.act(self.a,'enter');self.assertEqual(self.a['scene'],'town');self.assertEqual(self.b['scene'],'home');self.assertFalse(town.walkable(350,220));self.assertTrue(town.walkable(350,300));self.assertFalse(town.walkable(540,265,'sea'));self.assertTrue(town.walkable(*town.HARBOR,'sea'));self.assertIn('海岸',main.new_invite(self.r,self.a,'dungeon',self.t));self.act(self.a,'exit');self.assertEqual(self.a['scene'],'home')
    def test_plant_water_harvest(self):
        self.enter();self.a.update(x=420,y=400);self.b.update(x=420,y=400);self.act(self.a,'plant',plot=0,crop='tomato');d=town.data(self.w);ready=d['plots']['0']['ready'];self.act(self.b,'plant',plot=0,crop='wheat');self.assertEqual(self.w['coins'],98);self.act(self.b,'water',plot=0);self.assertEqual(d['plots']['0']['ready'],ready-18.75);self.act(self.a,'water',plot=0);self.assertEqual(d['plots']['0']['ready'],ready-18.75);self.assertIn('尚未',self.act(self.a,'harvest',plot=0));self.t=ready;self.act(self.b,'harvest',plot=0);self.assertEqual(d['tomatoes'],2);self.assertEqual(d['plots'],{});self.act(self.a,'harvest',plot=0);self.assertEqual(d['tomatoes'],2)
    def test_herb_and_sell(self):
        self.enter();self.a.update(x=420,y=400);self.act(self.a,'plant',plot=0,crop='herb');self.t+=50;self.act(self.a,'harvest',plot=0);self.assertEqual(self.w['life']['herbs'],2);self.a.update(x=650,y=300);self.act(self.a,'sell',resource='herbs');self.assertEqual(self.w['life']['herbs'],1);self.assertEqual(self.w['coins'],101);self.assertIn('未知',self.act(self.a,'sell',resource=['herbs']))
    def test_craft_and_capacity(self):
        self.enter();self.a.update(x=350,y=300);self.act(self.a,'craft',slot='weapon');p=adventure.profile(self.w,0);self.assertEqual(self.w['materials'],15);self.assertEqual(self.w['coins'],82);self.assertEqual(p['items'][0]['stats'],{'attack':6});self.assertEqual(adventure.profile(self.w,1)['items'],[]);self.assertTrue(adventure.manage(self.r,self.a,{'type':'combat_equip','item':p['items'][0]['id']}));self.assertEqual(adventure.stats(self.w,0,'vanguard')['attack'],6);p['items']*=24;self.assertIn('已满',self.act(self.a,'craft',slot='armor'));self.assertEqual(self.w['coins'],82)
    def test_sail_invite_cache_return(self):
        self.enter();self.a.update(x=870,y=460);self.assertIn('码头',main.new_invite(self.r,self.a,'sail',self.t));self.b.update(x=890,y=460);main.new_invite(self.r,self.a,'sail',self.t);inv=self.r['invite'];main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv['id']},self.t+1);self.assertEqual(self.r['bond'],{'mode':'sail','leader':0});self.assertEqual(self.b['x'],282);self.assertIn('宝箱',self.act(self.a,'cache'));self.a.update(x=735,y=175);self.b.update(x=757,y=175);self.act(self.a,'cache');self.assertEqual(self.w['coins'],108);self.act(self.b,'cache');self.assertEqual(self.w['coins'],108);self.assertIn('港口',self.act(self.a,'dock'));self.a.update(x=260,y=475);self.b.update(x=282,y=475);self.act(self.b,'dock');self.assertTrue(all(p['scene']=='town' for p in self.r['players'].values()));self.assertIsNone(self.r['bond'])
    def test_websocket_scene_and_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            main.DB=Path(d)/'world.db';main.rooms.clear()
            with TestClient(main.app) as c:
                with c.websocket_connect('/ws/TOWN32') as a:
                    a.send_json({'token':'a'*32});a.receive_json();a.receive_json()
                    with c.websocket_connect('/ws/TOWN32') as b:
                        b.send_json({'token':'b'*32});b.receive_json();b.receive_json();a.receive_json();r=main.rooms['TOWN32'];r['world']['coins']=10;pa=r['players']['a'*32];pa.update(x=910,y=335)
                        a.send_json({'type':'town','action':'enter'});self.assertEqual(a.receive_json()['players'][0]['scene'],'town');self.assertEqual(b.receive_json()['players'][1]['scene'],'home');pa.update(x=420,y=400,town_at=0)
                        a.send_json({'type':'town','action':'plant','plot':0,'crop':'wheat'});self.assertEqual(a.receive_json()['world']['coins'],8);self.assertEqual(b.receive_json()['world']['town']['plots']['0']['crop'],'wheat');self.assertEqual(main.load('TOWN32')['town']['plots']['0']['crop'],'wheat')
                    a.receive_json()

    def test_farm_food_integration(self):
        self.a.update(scene='interior',x=805,y=240);td=town.data(self.w);td.update(tomatoes=1,wheat=2);d=life.data(self.w);d['herbs']=1
        self.assertIn('田园炖菜',life.handle(self.r,self.a,{'action':'cook','recipe':'garden_stew'},self.t));self.assertEqual(td['tomatoes'],0);self.assertEqual(d['herbs'],0);self.assertEqual(d['meals']['fresh'],1)
        self.assertIn('麦香面包',life.handle(self.r,self.a,{'action':'cook','recipe':'wheat_bread'},self.t+1));self.assertEqual(td['wheat'],0);self.assertEqual(d['meals']['hearty'],1)
