import unittest,tempfile
from unittest.mock import patch
from pathlib import Path
from fastapi.testclient import TestClient
import exploration as e,town,main,life
from activities import migrate

class ExplorationTests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':100,'materials':20,'plants':[],'pet':0,'bridge':1,'furniture':[]});self.a={'id':0,'name':'A','x':870,'y':460,'scene':'town'};self.b={'id':1,'name':'B','x':890,'y':460,'scene':'town'};self.r={'world':self.w,'players':{'a':self.a,'b':self.b},'race':None,'activity':None,'bond':None};self.t=1000
    def act(self,p,a,**kw):self.t+=1;return e.handle(self.r,p,{'action':a,**kw},self.t)
    def together(self,scene,point):
        for i,p in enumerate((self.a,self.b)):p.update(scene=scene,x=point[0]+i*22,y=point[1])
    def sail(self):
        self.assertTrue(town.launch(self.r,0));e.begin(self.r)
    def island(self):
        self.sail();self.together('sea',e.LANDINGS[0]);self.act(self.a,'land')
    def test_landing_requires_both_and_records_once(self):
        self.sail();self.assertIn('登陆点',self.act(self.a,'land'));self.a.update(x=540,y=395);self.assertIn('登陆点',self.act(self.a,'land'));self.b.update(x=562,y=395);self.act(self.a,'land');self.assertEqual(self.a['scene'],'island');self.assertEqual(self.b['scene'],'island');self.assertIsNone(self.r['bond']);key=e.voyage(self.r)['island'];self.assertEqual(e.data(self.w)['islands'][key]['visits'],1);self.assertEqual(len(e.data(self.w)['journal']),1);self.act(self.b,'embark');self.assertEqual(self.r['bond']['leader'],1);self.act(self.a,'land');self.assertEqual(e.data(self.w)['islands'][key]['visits'],1)
    def test_shared_cache_cooldown_and_herbs(self):
        self.island();self.a.update(x=820,y=260);self.assertIn('一起',self.act(self.a,'island_cache'));self.b.update(x=842,y=260);self.act(self.a,'island_cache');self.assertEqual(self.w['coins'],112);self.act(self.b,'island_cache');self.assertEqual(self.w['coins'],112);self.a.update(x=465,y=365);self.act(self.a,'island_herbs');self.act(self.a,'island_herbs');self.assertEqual(life.data(self.w)['herbs'],3);self.assertEqual(self.w['materials'],23)
    def test_walkable_layouts_and_spawn(self):
        self.sail()
        for key,(_,obs) in e.ISLANDS.items():
            e.voyage(self.r)['island']=key
            for x,y,_ in obs:self.assertFalse(e.walkable(self.r,x,y))
            for point in [e.ISLAND_EXIT,(325,480),e.ISLAND_CACHE,e.ISLAND_HERBS]:self.assertTrue(e.walkable(self.r,*point))
    def test_fish_timing_tension_and_independence(self):
        self.sail();self.together('sea',e.FISH_SPOT)
        with patch('exploration.random.uniform',return_value=2):
            self.act(self.a,'cast');self.act(self.a,'hook');self.assertNotIn('0',self.r['fishing33']);self.act(self.a,'cast');self.act(self.b,'cast');self.t+=2;self.act(self.a,'hook');self.act(self.b,'hook');self.act(self.a,'reel');self.act(self.a,'reel');self.act(self.a,'reel');self.assertNotIn('0',self.r['fishing33']);self.assertIn('1',self.r['fishing33']);self.act(self.b,'reel');self.act(self.b,'reel');self.act(self.b,'rest');self.act(self.b,'reel');self.act(self.b,'rest');
            with patch('exploration.random.choices',return_value=['star']):self.act(self.b,'reel')
        self.assertEqual(e.data(self.w)['fish'],{'star':1});self.assertEqual(self.w['coins'],114);self.assertEqual(self.w['materials'],22);self.assertEqual(life.data(self.w)['fish'],1);self.assertEqual(self.r['fishing33'],{})
    def test_fishing_departure_cancels(self):
        self.sail();self.together('sea',e.FISH_SPOT);self.act(self.a,'cast');self.a['x']=300;e.cleanup_fishing(self.r,self.t);self.assertEqual(self.r['fishing33'],{})
    def test_world_event_single_reward_per_cycle(self):
        self.together('town',e.EVENT_SPOT);event=e.event(self.t+1);self.act(self.a,'event');self.act(self.b,'event');self.assertEqual(self.w['coins'],100+event['coins']);self.assertEqual(e.data(self.w)['event_count'],1);self.t=event['until'];self.act(self.b,'event');self.assertEqual(e.data(self.w)['event_count'],2);self.assertNotEqual(e.event(self.t)['cycle'],event['cycle']);self.assertEqual(e.event(self.t)['key'],e.event(self.t+10)['key'])
    def test_pet_unlock_and_owner(self):
        self.together('interior',life.PET);self.assertIn('解锁',self.act(self.a,'pet_species',species='fox'));self.act(self.a,'pet_follow');self.assertIn('伙伴',self.act(self.b,'pet_follow'));self.act(self.a,'pet_follow');self.act(self.b,'pet_follow');self.assertEqual(e.data(self.w)['pet_follow'],1);e.data(self.w)['islands']['fern']={'visits':1};self.act(self.a,'pet_species',species='fox');self.assertEqual(e.data(self.w)['pet_species'],'fox')
    def test_journal_cap_and_persistence(self):
        for i in range(90):e.record(self.w,'test',str(i),i)
        self.assertEqual(len(e.data(self.w)['journal']),80);self.assertEqual(e.data(self.w)['journal'][0]['title'],'10')
        old=main.DB
        try:
            with tempfile.TemporaryDirectory() as tmp:
                main.DB=Path(tmp)/'world.db';main.load('EXP33');main.save({'code':'EXP33','world':self.w});self.assertEqual(e.data(main.load('EXP33'))['journal'][-1]['title'],'89')
        finally:main.DB=old
    def test_return_from_island_disconnect_cleanup(self):
        self.island();town.land(self.r);e.clear(self.r);self.assertTrue(all(p['scene']=='town' for p in self.r['players'].values()));self.assertIsNone(e.voyage(self.r))
    def test_island_cache_persists_between_voyages(self):
        with patch('exploration.random.choice',return_value='fern'):
            self.island();self.together('island',e.ISLAND_CACHE);self.act(self.a,'island_cache');town.land(self.r);e.clear(self.r);self.together('town',town.DOCK);self.island();self.together('island',e.ISLAND_CACHE);self.assertIn('刷新',self.act(self.a,'island_cache'));self.assertEqual(self.w['coins'],112)
    def test_offline_companion_can_transfer_and_coast_blocks_water(self):
        self.together('interior',life.PET);self.act(self.a,'pet_follow');self.r['players'].pop('a');self.act(self.b,'pet_follow');self.assertEqual(e.data(self.w)['pet_follow'],1);self.assertFalse(e.walkable(self.r,990,175));self.assertFalse(e.walkable(self.r,150,480))
