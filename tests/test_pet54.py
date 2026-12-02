import unittest, json
import exploration as e, life, atmosphere, main
from activities import migrate
from unittest.mock import patch
class Pet54Tests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':0,'materials':0,'plants':[],'bridge':1,'furniture':[],'pet_name':'团团'});self.p={'id':0,'scene':'interior','x':480,'y':475};self.q={'id':1,'scene':'interior','x':520,'y':475};self.r={'world':self.w,'players':{'a':self.p,'b':self.q}};self.t=100
    def act(self,a,p=None,**kw):
        self.t+=1;return e.handle(self.r,p or self.p,dict(action=a,**kw),self.t)
    def test_migration_and_species(self):
        life.data(self.w)['pet_affection']=12;e.data(self.w)['pet_species']='fox';e.pet_data(self.w);self.assertEqual(e.pet_stage(self.w),2);self.assertEqual(life.data(self.w)['pet_name'],'团团');self.assertEqual(e.data(self.w)['pet_species'],'fox');self.act('pet_species',species='dog');self.assertEqual(life.data(self.w)['pet_affection'],12);self.act('pet_species',species='rabbit');self.assertEqual(e.data(self.w)['pet_species'],'rabbit');self.act('pet_species',species=[]);self.assertEqual(e.data(self.w)['pet_species'],'rabbit')
    def test_shared_cooldown_and_growth(self):
        self.r['ambient_pet']={'scene':'interior','x':480,'y':475};life.data(self.w)['pet_affection']=2;self.act('pet_play');self.assertEqual(e.pet_stage(self.w),1);self.act('pet_touch',self.q);self.assertEqual(life.data(self.w)['pet_affection'],3);self.t+=21;self.act('pet_touch',self.q);self.assertEqual(life.data(self.w)['pet_affection'],4);self.assertEqual(e.pet_data(self.w)['plays'],1);self.assertEqual(self.w['coins'],0)
    def test_distance_and_busy(self):
        self.r['ambient_pet']={'scene':'forest','x':480,'y':475};self.assertIn('靠近',self.act('pet_touch'));self.p.update(scene='forest',x=480,y=475);self.act('pet_touch');self.assertEqual(life.data(self.w)['pet_affection'],1);self.assertIn('小屋',self.act('pet_nest',nest='rose'));self.r['invite']={'id':'x'};self.assertIn('结束',self.act('pet_play'))
    def test_search_offline_no_expiry_and_single_claim(self):
        self.act('pet_search');d=e.pet_data(self.w);ready=d['search']['ready'];self.act('pet_search',self.q);self.assertEqual(d['searches'],1);self.act('pet_collect');self.assertEqual(d['finds'],{});self.r['world']=self.w=json.loads(json.dumps(self.w));self.t=ready+100000;self.act('pet_collect',self.q);d=e.pet_data(self.w);self.assertEqual(d['finds'],{'shell':1});self.act('pet_collect');self.assertEqual(d['finds'],{'shell':1});self.assertEqual(len(e.data(self.w)['journal']),1);self.assertEqual(self.w['coins'],0);self.act('pet_search');self.assertEqual(d['search']['kind'],'flower')
    def test_personality_and_nest(self):
        self.act('pet_personality',personality='playful');self.act('pet_nest',self.q,nest='rose');self.act('pet_nest',nest=[]);self.assertEqual(e.pet_data(self.w)['nest'],'rose');self.assertEqual(e.pet_data(self.w)['personality'],'playful')
        self.p.update(x=900,y=500);self.q.update(x=900,y=500)
        with patch('atmosphere.clock',return_value={'phase':'day','weather':'clear'}):
            atmosphere.step(self.r,20,main.walkable);self.assertEqual(self.r['ambient_pet']['mode'],'wander');self.act('pet_personality',personality='quiet');e.pet_data(self.w)['personality']='quiet';atmosphere.step(self.r,20.5,main.walkable);self.assertEqual(self.r['ambient_pet']['mode'],'rest')
    def test_outdoor_return_and_follow_switch(self):
        self.act('pet_follow');self.p.update(scene='forest',x=600,y=450);atmosphere.step(self.r,100,main.walkable);self.assertEqual(self.r['ambient_pet']['scene'],'forest');self.act('pet_follow');self.assertIsNone(e.data(self.w)['pet_follow']);atmosphere.step(self.r,101,main.walkable);self.assertEqual(self.r['ambient_pet']['scene'],'interior')
