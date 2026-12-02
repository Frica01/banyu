import unittest,json
import life,exploration,homecoming,main
from activities import migrate

class Homecoming56(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':0,'materials':0,'interior':[]})
        self.a={'id':0,'name':'A','scene':'interior','x':650,'y':505};self.b={**self.a,'id':1,'name':'B'}
        self.r={'world':self.w,'players':{'a':self.a,'b':self.b}};self.t=100
    def act(self,p,action,**kw):return homecoming.handle(self.r,p,dict(action=action,**kw),self.t)
    def view(self,slot):return homecoming.snapshot(self.w,slot)
    def test_private_ack_and_exact_ids(self):
        homecoming.note(self.w,[0,1],'flower','花开了',100)
        i=self.view(0)['pending'][0]['id'];homecoming.note(self.w,[0],'home','新变化',101)
        self.assertTrue(self.act(self.a,'ack',ids=[i])[0]);self.assertEqual(len(self.view(0)['pending']),1);self.assertEqual(len(self.view(1)['pending']),1)
        j=self.view(0)['pending'][0]['id'];self.assertFalse(self.act(self.b,'ack',ids=[j])[0]);self.assertEqual(len(self.view(0)['pending']),1)
        self.assertFalse(self.act(self.a,'ack',ids='bad')[0])
    def test_timers_restart_and_harvest(self):
        life.home_data(self.w)['flowers']={'0':{'kind':'tulip','ready':110}}
        exploration.pet_data(self.w)['search']={'kind':next(iter(exploration.PET_FINDS)),'ready':120,'by':0}
        self.assertFalse(homecoming.sync(self.w,100));self.assertTrue(homecoming.sync(self.w,130));self.assertEqual(len(self.view(0)['pending']),2)
        self.w=self.r['world']=json.loads(json.dumps(self.w));self.assertFalse(homecoming.sync(self.w,999));self.assertEqual(len(self.view(1)['pending']),2)
        life.home_data(self.w)['flowers'].clear();self.assertTrue(homecoming.sync(self.w,999));self.assertEqual(len(self.view(1)['pending']),2)
        life.home_data(self.w)['flowers']['0']={'kind':'tulip','ready':1001};self.assertTrue(homecoming.sync(self.w,1002));self.assertEqual(len(self.view(1)['pending']),3)
    def test_tree_once_after_watering(self):
        tree=life.home_data(self.w)['tree'];tree.update(planted_at=10,watered_by=[0,1]);self.assertFalse(homecoming.sync(self.w,489));self.assertTrue(homecoming.sync(self.w,490));self.assertFalse(homecoming.sync(self.w,9999));self.assertEqual(len(self.view(0)['pending']),1)
    def test_surprise_private_and_only_recipient_opens(self):
        self.assertTrue(self.act(self.a,'leave',kind='note',text='给你')[0]);self.assertFalse(self.view(0)['gift']);self.assertTrue(self.view(0)['outgoing']);g=self.view(1)['gift'];self.assertNotIn('text',g);self.assertNotIn('kind',g);self.assertFalse(self.act(self.a,'open',id=g['id'])[0]);self.assertFalse(self.act(self.a,'leave',kind='note',text='覆盖')[0]);self.assertTrue(self.act(self.b,'open',id=g['id'])[0]);self.assertFalse(self.act(self.b,'open',id=g['id'])[0]);self.assertEqual(self.view(1)['keepsakes'][0]['text'],'给你');self.assertEqual(self.view(0)['keepsakes'],[])
    def test_bouquet_atomic_and_no_loss(self):
        d=life.flower_data(self.w);d['bouquets']={'rose':2};self.a['scene']='home';self.assertFalse(self.act(self.a,'leave',kind='rose')[0]);self.a['scene']='interior';self.assertFalse(self.act(self.a,'leave',kind='rose',text='x'*121)[0]);self.assertTrue(self.act(self.a,'leave',kind='rose')[0]);self.assertEqual(d['bouquets']['rose'],1);self.assertFalse(self.act(self.a,'leave',kind='rose')[0]);self.assertEqual(d['bouquets']['rose'],1);self.assertTrue(self.act(self.b,'open',id=self.view(1)['gift']['id'])[0]);self.assertEqual(self.view(1)['keepsakes'][0]['kind'],'rose');self.assertEqual(self.w['coins'],0)
    def test_actual_domain_events_and_failed_action(self):
        life.design_change(self.w,self.a,'布置沙发',100);life.flower_note(self.w,self.b,'采摘玫瑰',101)
        self.assertEqual(self.view(0)['pending'][0]['kind'],'flower');self.assertEqual(self.view(1)['pending'][0]['kind'],'home');self.assertFalse(self.act(self.a,'leave',kind='note',text='')[0]);self.assertEqual(len(self.view(1)['pending']),1)
    def test_ack_does_not_read_mail_or_open_gift(self):
        self.w['mail42']=[{'read':False}];self.act(self.a,'leave',kind='note',text='hello');self.act(self.b,'ack',ids=[v['id'] for v in self.view(1)['pending']]);self.assertFalse(self.w['mail42'][0]['read']);self.assertIsNotNone(self.view(1)['gift'])
    def test_snapshot_filters_private_root(self):
        r={'world':self.w,'players':{},'race':None,'activity':None};self.act(self.a,'leave',kind='note',text='secret-message');s=main.state(r,1,100);self.assertNotIn('home56',s['world']);self.assertNotIn('secret-message',json.dumps(s));self.assertIsNone(main.state(r,None,100)['homecoming'])
