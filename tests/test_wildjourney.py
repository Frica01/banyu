import json,unittest
import wildjourney as w, navigation as nav, atmosphere, life

class WildTests(unittest.TestCase):
    def setUp(self):
        self.world={'coins':0,'navigation':{},'unlocked':[]}
        self.p={'id':0,'scene':'forest','x':985,'y':435}
        self.q={'id':1,'scene':'forest','x':320,'y':505}
        self.room={'world':self.world,'players':{'a':self.p,'b':self.q}}
    def test_gates_and_geometry(self):
        for src,dst,point,arrival,back,return_point in w.LINKS:
            self.assertTrue(nav.walkable(src,*point))
            self.assertTrue(nav.walkable(dst,*arrival))
            self.assertTrue(nav.walkable(dst,*back))
            self.assertTrue(nav.walkable(src,*return_point))
            self.p.update(scene=src,x=point[0],y=point[1])
            self.assertIn('抵达',nav.change(self.room,self.p,dst,100,lambda *a:True))
            self.assertEqual((self.p['x'],self.p['y']),arrival)
            self.assertEqual(self.q['scene'],'forest')
            self.p.update(x=back[0],y=back[1])
            self.assertIn('抵达',nav.change(self.room,self.p,src,105,lambda *a:True))
        for q in w.TARGETS.values():self.assertTrue(nav.walkable(q[0],*q[1]),q)
        for key,obs in w.OBSTACLES.items():
            for x,y,_ in obs:self.assertFalse(nav.walkable(key,x,y))
        for q in w.EVENTS.values():self.assertTrue(nav.walkable(q[0],*q[1]),q)
    def act(self,key,t=120,action='discover',cycle=None,p=None):
        return w.handle(self.room,p or self.p,{'target':key,'action':action,'cycle':cycle},t)[0]
    def at(self,key,p=None):
        scene,point,*_=w.TARGETS[key];(p or self.p).update(scene=scene,x=point[0],y=point[1])
    def test_discovery_and_shared_cache(self):
        before=json.dumps(self.world,sort_keys=True);w.snapshot(self.world,120)
        self.assertEqual(before,json.dumps(self.world,sort_keys=True))
        self.assertFalse(self.act('bamboo_bell'));self.at('bamboo_bell')
        self.assertTrue(self.act('bamboo_bell'));self.assertFalse(self.act('bamboo_bell'))
        self.at('ruins_cache');self.assertFalse(self.act('ruins_cache'))
        self.at('ruins_cache',self.q);self.assertTrue(self.act('ruins_cache'))
        self.assertFalse(self.act('ruins_cache',p=self.q))
        self.world=json.loads(json.dumps(self.world));self.room['world']=self.world
        self.assertEqual(sum(x['found'] for x in w.snapshot(self.world,120)['catalogue']),2)
        self.assertEqual(self.world['coins'],15)
    def test_wildlife_and_event_cycle(self):
        self.at('ruins_moth')
        day=next(t for t in range(300) if atmosphere.clock(t)['phase']=='day')
        night=next(t for t in range(300) if atmosphere.clock(t)['phase']=='night')
        self.assertFalse(self.act('ruins_moth',day));self.assertTrue(self.act('ruins_moth',night))
        ev=w.event(600);self.p.update(scene=ev['scene'],x=ev['point'][0],y=ev['point'][1])
        self.assertFalse(self.act(ev['id'],600,'event',0))
        self.assertTrue(self.act(ev['id'],600,'event',ev['cycle']))
        self.assertFalse(self.act(ev['id'],600,'event',ev['cycle']))
        self.assertTrue(w.snapshot(self.world,600)['event']['claimed'])
        self.assertFalse(w.snapshot(self.world,1200)['event']['claimed'])

    def test_repeat_animals_readonly_and_conditions_unchanged(self):
        for key in ('bamboo_deer','ruins_moth','bay_kingfisher'):
            self.at(key);self.at(key,self.q)
            rule=w.TARGETS[key][4]
            yes=next(t for t in range(2400) if w.visible(rule,t))
            no=next(t for t in range(2400) if not w.visible(rule,t))
            self.assertFalse(self.act(key,no))
            self.assertTrue(self.act(key,yes))
            before=json.dumps(self.world,sort_keys=True)
            updated,msg=w.handle(self.room,self.q,{'target':key,'action':'discover'},yes)
            self.assertFalse(updated);self.assertIn('再次观察',msg)
            self.assertEqual(before,json.dumps(self.world,sort_keys=True))
            self.assertFalse(self.act(key,no,p=self.q))
            self.q['x']+=200
            self.assertFalse(self.act(key,yes,p=self.q))
            self.assertEqual(before,json.dumps(self.world,sort_keys=True))
