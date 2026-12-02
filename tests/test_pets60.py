import unittest, json
import pets60 as pets, main, life, exploration, atmosphere, house60, collections58, homecoming
from activities import migrate

class PetFamilyTests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':7,'materials':3,'pet_name':'小橘'});life.data(self.w)['pet_affection']=12
        self.a={'id':0,'scene':'interior','x':480,'y':475};self.b={'id':1,'scene':'interior','x':540,'y':475};self.r={'world':self.w,'players':{'a':self.a,'b':self.b}};self.t=1000
    def act(self,a,p=None,**kw):
        self.t+=21;return pets.handle(self.r,p or self.a,{'action':a,'revision':pets.data(self.w)['revision'],**kw},self.t)
    def adopt(self,k='dog'):
        self.assertTrue(self.act('adopt',species=k)[0]);f=pets.data(self.w)['pets'][-1];self.r.setdefault('pets60_runtime',{})[f['id']]={'scene':'interior','x':480,'y':475,'mode':'rest','follow':None,'switch_at':self.t+100};return f
    def test_legacy_and_adopt(self):
        self.adopt();self.adopt('rabbit');self.assertFalse(self.act('adopt',species='cat')[0]);self.assertEqual(life.data(self.w)['pet_affection'],12);self.assertEqual(life.data(self.w)['pet_name'],'小橘');self.assertEqual((self.w['coins'],self.w['materials']),(7,3));self.assertEqual(len(homecoming.snapshot(self.w,1)['pending']),2)
    def test_validation(self):
        self.assertFalse(self.act('adopt',species=[])[0]);self.assertFalse(self.act('adopt',species='fox')[0]);self.assertFalse(self.act('adopt',species='dog',name='x'*13)[0]);self.a['scene']='yard60';self.assertFalse(self.act('adopt',species='dog')[0]);self.a['scene']='interior';self.adopt();self.assertFalse(self.act('adopt',species='rabbit',revision=0)[0]);self.assertFalse(self.act('name',id=True,value='bad')[0]);self.r['combat']={ 'phase':'playing'};self.assertFalse(self.act('touch',id=1)[0])
    def test_independent_growth(self):
        a=self.adopt();b=self.adopt('rabbit');self.assertTrue(self.act('play',id=1)[0]);self.assertFalse(pets.handle(self.r,self.b,{'action':'touch','id':1,'revision':pets.data(self.w)['revision']},self.t+1)[0]);self.assertTrue(self.act('touch',self.b,id=2)[0]);self.assertEqual((a['affection'],b['affection'],a['plays'],b['plays']),(1,1,1,0));self.assertEqual(life.data(self.w)['pet_affection'],12)
    def test_gift_and_restart(self):
        f=self.adopt();[self.act('play',id=1) for _ in range(3)];self.assertEqual(f['milestones'][0]['count'],3);k=f['gift'];self.assertTrue(k);self.w=self.r['world']=json.loads(json.dumps(self.w));self.t+=100000;self.assertTrue(self.act('gift',self.b,id=1)[0]);self.assertFalse(self.act('gift',id=1)[0]);self.assertEqual(exploration.pet_data(self.w)['finds'][k],1);collections58.sync(self.w);self.assertIn('petfind_'+k,self.w['collection58']['owned'])
    def test_setting_and_unlock(self):
        f=self.adopt();self.assertFalse(self.act('accessory',id=1,value='rose')[0]);self.assertTrue(self.act('accessory',id=1,value='lavender')[0]);self.assertTrue(self.act('name',id=1,value='团子')[0]);self.assertTrue(self.act('nest',id=1,value='rose')[0]);self.assertTrue(self.act('personality',id=1,value='quiet')[0]);self.assertEqual((f['name'],f['nest'],f['personality']),('团子','rose','quiet'))
    def test_follow_cross_scene(self):
        self.adopt();self.assertTrue(self.act('follow',id=1)[0]);self.assertFalse(self.act('follow',self.b,id=1)[0]);self.a.update(scene='yard60',x=600,y=455);atmosphere.step(self.r,self.t,main.walkable);v=pets.snapshot(self.r)[0];self.assertEqual(v['scene'],'yard60');self.assertTrue(atmosphere.valid(self.r,v['scene'],v['x'],v['y'],main.walkable));self.a['scene']='sea';atmosphere.step(self.r,self.t+1,main.walkable);self.assertIsNone(pets.snapshot(self.r)[0]['follow'])
    def test_autonomous_valid_rooms(self):
        self.adopt();self.adopt('rabbit');house60.handle(self.r,self.a,{'action':'expand','room':'bedroom','revision':0},self.t);house60.handle(self.r,self.a,{'action':'expand','room':'kitchen60','revision':1},self.t+1)
        seen=set()
        for i in range(600):
            t=self.t+i*.5;pets.step(self.r,t,.5,lambda r,s,x,y:atmosphere.valid(r,s,x,y,main.walkable),'day')
            for v in pets.snapshot(self.r):seen.add(v['scene']);self.assertTrue(atmosphere.valid(self.r,v['scene'],v['x'],v['y'],main.walkable))
        self.assertTrue({'yard60','interior','bedroom','kitchen60'}<=seen)
    def test_distance_and_runtime_not_saved(self):
        self.adopt();self.a.update(x=850,y=400);self.assertFalse(self.act('play',id=1)[0]);self.assertFalse(self.act('gift',id=1)[0]);self.assertNotIn('pets60_runtime',self.w);self.assertEqual(pets.snapshot({'world':self.w}),[])
