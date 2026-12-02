import json,unittest
from activities import migrate
import coastfarm as farm, navigation as nav, main

class CoastFarmTests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':0,'materials':0,'plants':[],'furniture':[],'bridge':0})
        self.p={'id':0,'scene':'home','x':330,'y':310}
        self.q={'id':1,'scene':'home','x':340,'y':310}
        self.r={'world':self.w,'players':{'a':self.p,'b':self.q}}
    def action(self,key,action,t=100,p=None):
        return farm.handle(self.r,p or self.p,{'target':key,'action':action},t)[0]
    def at(self,key,p=None):
        p=p or self.p;p.update(scene=farm.SCENE,x=farm.TARGETS[key]['point'][0],y=farm.TARGETS[key]['point'][1])
    def test_connected_district_preserves_legacy_coordinates(self):
        self.assertTrue(main.walkable(*farm.GATE,self.w))
        self.assertTrue(main.walkable(*farm.RETURN,self.w))
        self.assertIn(farm.SCENE,nav.snapshot(self.r)['names'])
        self.assertFalse(self.action('chicken','feed'))
        self.p.update(x=farm.GATE[0],y=farm.GATE[1])
        self.assertIn('抵达',nav.change(self.r,self.p,farm.SCENE,100,main.walkable))
        self.assertEqual(self.q['scene'],'home')
        self.assertIn(farm.SCENE,nav.visited(self.w,self.p))
        for q in farm.TARGETS.values():self.assertTrue(nav.walkable(farm.SCENE,*q['point']),q)
        for x,y,_ in farm.OBSTACLES:self.assertFalse(nav.walkable(farm.SCENE,x,y))
        self.p.update(x=farm.ENTRY[0],y=farm.ENTRY[1])
        self.assertIn('抵达',nav.change(self.r,self.p,'home',104,main.walkable))
        self.assertEqual((self.p['x'],self.p['y']),farm.RETURN)
    def test_shared_feed_collect_and_restart(self):
        before=json.dumps(self.w,sort_keys=True);farm.snapshot(self.w,100)
        self.assertEqual(before,json.dumps(self.w,sort_keys=True))
        for key in farm.ANIMALS:
            self.at(key);self.at(key,self.q)
            self.assertTrue(self.action(key,'feed'))
            self.assertFalse(self.action(key,'feed',101,self.q))
            self.assertFalse(self.action(key,'collect',189))
            self.w=json.loads(json.dumps(self.w));self.r['world']=self.w
            self.assertTrue(self.action(key,'collect',190,self.q))
            self.assertFalse(self.action(key,'collect',191))
            self.assertEqual(farm.snapshot(self.w,191)['animals'][key]['stock'],1)
    def test_discover_once_and_busy(self):
        self.at('shell');self.r['invite']={'id':'x'}
        self.assertFalse(self.action('shell','discover'))
        self.r.pop('invite')
        self.assertTrue(self.action('shell','discover'))
        self.at('shell',self.q)
        self.assertFalse(self.action('shell','discover',101,self.q))
        self.assertEqual(farm.snapshot(self.w,102)['found'],['shell'])
