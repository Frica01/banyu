import unittest, json, copy
import activities, life, house60, hearth60, decor60, homecoming

class Hearth60(unittest.TestCase):
    def setUp(self):
        self.w=activities.migrate({'coins':30,'materials':15,'life':{'fish':2,'herbs':2},'town':{'wheat':2},'interior':[{'item':'table','slot':0,'pos':[520,350]},{'item':'sofa','slot':1,'pos':[680,350]}]})
        self.a={'id':0,'name':'A','scene':'interior','x':800,'y':280};self.b={'id':1,'name':'B','scene':'interior','x':755,'y':280};self.r={'world':self.w,'players':{'a':self.a,'b':self.b}};self.t=100;self.d=hearth60.data(self.w)
    def act(self,action,p=None,**kw):
        self.t+=1;return hearth60.handle(self.r,p or self.a,{'action':action,'revision':self.d['revision'],**kw},self.t)[0]
    def prepare(self,recipe='fish_stew'):
        self.assertTrue(self.act('start',recipe=recipe));self.assertTrue(self.act('step',step='wash'));self.assertTrue(self.act('step',self.b,step='cut'));self.assertTrue(self.act('step',step='cook'))
    def serve(self):
        self.a.update(x=498,y=390);self.b.update(x=542,y=390);self.assertTrue(self.act('serve',slot=0));return self.w['interior'][0]
    def test_cooperative_cook_atomic(self):
        self.assertTrue(self.act('start',recipe='fish_stew'));self.assertFalse(self.act('step',step='cut'));self.assertFalse(self.act('step',revision=0,step='wash'));self.assertTrue(self.act('step',step='wash'));self.assertTrue(self.act('step',self.b,step='cut'));self.assertEqual(self.w['life']['fish'],2);self.assertTrue(self.act('step',step='cook'));self.assertEqual(self.w['life']['fish'],1);self.assertEqual(self.d['ready']['interior']['by'],[0,1]);self.assertEqual(self.w['life']['meals'],{})
    def test_insufficient_and_cancel(self):
        self.w['life']['fish']=0;self.assertTrue(self.act('start',recipe='fish_stew'));self.assertTrue(self.act('step',step='wash'));self.assertTrue(self.act('step',step='cut'));before=copy.deepcopy(self.d);self.assertFalse(self.act('step',step='cook'));self.assertEqual(self.d,before);self.assertTrue(self.act('cancel'));self.assertEqual(self.w['life']['herbs'],2)
    def test_async_portions_and_replay(self):
        self.prepare();f=self.serve();self.assertTrue(self.act('eat',slot=0));self.assertFalse(self.act('eat',slot=0));self.assertEqual(f['supper60']['eaten'],[0]);restored=json.loads(json.dumps(self.w));self.assertEqual(restored['interior'][0]['supper60']['eaten'],[0]);self.assertTrue(self.act('eat',self.b,slot=0));self.assertNotIn('supper60',f);self.assertEqual(self.a['lifePose']['kind'],'eat');self.assertEqual(self.b['lifePose']['kind'],'eat');self.assertTrue(any('都享用' in x['title'] for x in homecoming.snapshot(self.w,0)['pending']))
    def test_free_tea_and_discard(self):
        before=copy.deepcopy(self.w['life']);self.prepare('tea');self.assertFalse(self.act('discard'));self.assertTrue(self.act('discard',confirm=True));self.assertEqual(self.w['life'],before);self.prepare('tea');f=self.serve();self.assertFalse(self.act('clear',slot=0));self.assertTrue(self.act('clear',slot=0,confirm=True));self.assertNotIn('supper60',f)
    def test_proximity_room_and_validation(self):
        self.assertFalse(self.act('start',recipe=[]));self.a.update(x=320,y=500);self.assertFalse(self.act('start',recipe='tea'));self.a.update(scene='home',x=805,y=240);self.assertFalse(self.act('start',recipe='tea'));self.a.update(scene='interior');self.r['bond']={'mode':'hand'};self.assertFalse(self.act('start',recipe='tea'))
    def test_table_guard(self):
        self.prepare();f=self.serve();revision=life.design_data(self.w)['revision'];self.assertIn('先收拾',life.design_action(self.r,self.a,{'action':'layout_store','slot':0,'revision':revision},300));self.assertFalse(decor60.handle(self.r,self.a,{'action':'pack','slot':0,'room':'interior','revision':revision,'storageRevision':0},301)[0]);self.assertIn('supper60',f)
    def test_read_rest_and_exit(self):
        self.a.update(x=658,y=390);self.b.update(x=702,y=390);self.assertTrue(self.act('read',slot=1));self.assertTrue(self.act('rain',self.b,slot=1));self.assertFalse(self.act('sleep',slot=1));self.assertTrue(self.act('leave'));self.assertNotIn('lifePose',self.a);life.clear_stale_pose(self.r,self.b,self.t+100);self.assertIn('lifePose',self.b);self.b['scene']='home';life.clear_stale_pose(self.r,self.b,self.t+101);self.assertNotIn('lifePose',self.b)
    def test_room_scoped_and_legacy(self):
        self.prepare('tea');self.a.update(x=575,y=505);house60.handle(self.r,self.a,{'room':'bedroom','action':'expand','revision':0},200);house60.handle(self.r,self.a,{'room':'kitchen60','action':'expand','revision':1},201);self.a.update(scene='kitchen60',x=805,y=280);self.assertTrue(self.act('start',recipe='tea'));self.assertIn('interior',self.d['ready']);self.assertIn('kitchen60',self.d['drafts']);self.assertIn('完成',life.handle(self.r,self.a,{'action':'cook','recipe':'fish_stew'},202));self.assertEqual(self.w['life']['meals']['hearty'],1)
