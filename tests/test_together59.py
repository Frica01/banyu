import json,unittest
from activities import migrate
import together59 as t, life, exploration, collections58, dates57, main, homecoming

class Together59(unittest.TestCase):
 def setUp(self):
  self.w=migrate({'coins':0,'materials':0,'bridge':1});self.a={'id':0,'name':'A','scene':'home','x':570,'y':270};self.b={'id':1,'name':'B','scene':'home','x':570,'y':270};self.r={'world':self.w,'players':{'a':self.a,'b':self.b}};self.d=t.data(self.w);self.now=100
 def send(self,p,action,revision=None,**kw):
  self.now+=1;c=self.d['cards'][str(p['id'])];return t.handle(self.r,p,dict(action=action,revision=c['revision'] if revision is None else revision,**kw),self.now)
 def test_old_save_and_independent_notes(self):
  self.assertTrue(self.send(self.a,'note',text='回家吃饭')[0]);self.assertTrue(self.send(self.b,'note',text='好呀')[0]);self.assertEqual(self.d['cards']['0']['note'],'回家吃饭');self.assertTrue(self.send(self.a,'note',text='')[0]);self.assertEqual(self.d['cards']['1']['note'],'好呀');self.assertEqual(len(homecoming.snapshot(self.w,1)['pending']),2)
 def test_validation_and_stale(self):
  self.assertFalse(self.send(self.a,'note',text='a'*101)[0]);self.assertFalse(self.send(self.a,'plan',kind=[])[0]);self.assertFalse(self.send(self.a,'note',revision=True,text='x')[0]);self.assertTrue(self.send(self.a,'note',text='x')[0]);self.assertFalse(self.send(self.a,'plan',revision=0,kind='flower')[0]);self.r['combat']={'active':True};self.assertFalse(self.send(self.a,'plan',kind='flower')[0]);self.assertIsNone(self.d['cards']['0']['plan'])
 def test_flower_actual_success_and_repeat(self):
  self.send(self.a,'plan',kind='flower');self.w['home44']={'flowers':{'0':{'kind':'rose','ready':200}}};life.handle(self.r,self.b,{'action':'flower_harvest','bed':0},150);self.assertEqual(self.d['cards']['0']['plan'],'flower');life.handle(self.r,self.b,{'action':'flower_harvest','bed':0},201);self.assertIsNone(self.d['cards']['0']['plan']);self.assertEqual(self.d['history'][0]['by'],1);life.handle(self.r,self.b,{'action':'flower_harvest','bed':0},202);self.assertEqual(len(self.d['history']),1);self.assertEqual(self.w['coins'],0)
 def test_pet_cooldown(self):
  self.send(self.a,'plan',kind='pet');self.b.update(scene='interior',x=480,y=475);life.data(self.w)['pet_at']=200;exploration.pet_action(self.r,self.b,{'action':'pet_play'},150);self.assertEqual(self.d['cards']['0']['plan'],'pet');exploration.pet_action(self.r,self.b,{'action':'pet_play'},201);self.assertIsNone(self.d['cards']['0']['plan'])
 def test_discover_requires_new_evidence(self):
  self.send(self.a,'plan',kind='discover');self.b.update(x=760,y=495);self.assertTrue(collections58.handle(self.r,self.b,{'action':'discover','item':'shell'},201)[0]);self.assertIsNone(self.d['cards']['0']['plan']);self.send(self.a,'plan',kind='discover');self.assertFalse(collections58.handle(self.r,self.b,{'action':'discover','item':'shell'},202)[0]);self.assertEqual(self.d['cards']['0']['plan'],'discover')
 def test_date_completion_and_two_plans(self):
  self.a.update(x=543,y=295,look=0);self.b.update(x=587,y=295,look=1);self.send(self.a,'plan',kind='date');self.send(self.b,'plan',kind='date');self.assertIsNone(dates57.start(self.r,'garden',110,main.walkable));key=self.r['date57']['id'];dates57.handle(self.r,self.b,{'action':'save','id':key},111);self.assertEqual(len(self.d['history']),0);dates57.handle(self.r,self.b,{'action':'save','id':key},119);self.assertEqual(len(self.d['history']),2);self.assertIsNone(self.d['cards']['1']['plan']);self.assertEqual(self.w['coins'],0)
 def test_offline_serialization_no_expiry(self):
  self.send(self.a,'note',text='下次再见');self.send(self.a,'plan',kind='flower');self.w=json.loads(json.dumps(self.w));self.r['world']=self.w;self.d=t.data(self.w);self.assertEqual(self.d['cards']['0']['plan'],'flower');self.assertEqual(self.d['cards']['0']['note'],'下次再见');self.now+=999999;self.assertTrue(self.send(self.a,'plan',kind=None)[0]);self.assertEqual(self.d['history'],[])
 def test_history_bounded(self):
  for i in range(30):self.send(self.a,'plan',kind='pet');t.complete(self.w,self.b,'pet',self.now)
  self.assertEqual(len(self.d['history']),24);self.assertIsNone(self.d['cards']['0']['plan'])
