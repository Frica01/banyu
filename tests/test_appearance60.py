import unittest,copy
import appearance60 as a, main, dates57, homecoming
from activities import migrate

class AppearanceTests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':5,'materials':7,'bridge':0,'furniture':[],'plants':[]})
        self.p={'id':0,'name':'A','look':0,'x':543,'y':295,'scene':'home'}
        self.q={'id':1,'name':'B','look':1,'x':587,'y':295,'scene':'home'}
        self.r={'world':self.w,'players':{'a':self.p,'b':self.q}}
        a.attach(self.w,self.p);a.attach(self.w,self.q)
    def apply(self,p=None,revision=0,config=None,**kw):
        return a.handle(self.r,p or self.p,dict(action='apply',revision=revision,config=dict(a.DEFAULT) if config is None else config,**kw),1000)
    def test_legacy_default(self):
        self.assertFalse(self.p['appearance60']['active']);self.assertFalse(self.q['appearance60']['active']);self.assertEqual(self.q['look'],1)
    def test_free_and_independent(self):
        c=dict(a.DEFAULT,hair='bun',bottom='dress',head='bow',accessory='scarf');self.assertTrue(self.apply(config=c)[0]);self.assertEqual(self.p['appearance60']['config'],c);self.assertFalse(self.q['appearance60']['active']);self.assertEqual((self.w['coins'],self.w['materials']),(5,7));self.assertTrue(self.apply(self.q)[0]);self.assertEqual(self.p['appearance60']['config'],c)
    def test_bad_values(self):
        for bad in [[],{},dict(a.DEFAULT,hair=[]),dict(a.DEFAULT,head='unknown'),dict(a.DEFAULT,slot=1)]:self.assertFalse(self.apply(config=bad)[0]);self.assertEqual(self.p['appearance60']['revision'],0)
        self.assertFalse(self.apply(revision=True)[0])
    def test_stale_and_idempotent(self):
        self.assertTrue(self.apply()[0]);self.assertFalse(self.apply(config=dict(a.DEFAULT,hair='long'))[0]);self.assertTrue(self.apply(revision=1)[0]);self.assertEqual(self.p['appearance60']['revision'],1);self.assertEqual(len(homecoming.data(self.w)['pending']['1']),1)
    def test_classic_and_restore(self):
        self.apply(config=dict(a.DEFAULT,topColor='rose'));self.assertTrue(a.classic(self.w,self.p));self.assertFalse(self.p['appearance60']['active']);self.assertEqual(self.p['appearance60']['revision'],2);self.assertEqual(self.p['appearance60']['config']['topColor'],'rose');self.assertTrue(self.apply(revision=2,config=self.p['appearance60']['config'])[0]);self.assertTrue(self.p['appearance60']['active'])
    def test_busy(self):
        for k in a.BUSY:
            self.r[k]={'active':True};self.assertFalse(self.apply()[0]);self.r.pop(k)
    def test_attachment_copies_and_reconnect(self):
        self.apply();self.p['appearance60']['config']['hair']='long';a.attach(self.w,self.p);self.assertEqual(self.p['appearance60']['config']['hair'],'short');other=copy.deepcopy(self.p);a.attach(copy.deepcopy(self.w),other);self.assertEqual(other['appearance60'],self.p['appearance60'])
    def test_date_captures_appearance(self):
        self.apply(config=dict(a.DEFAULT,hair='bob'));self.assertIsNone(dates57.start(self.r,'garden',1000,main.walkable));d=self.r['date57'];dates57.handle(self.r,self.p,{'action':'save','id':d['id']},1005);record=dates57.data(self.w)['album'][0];self.assertEqual(record['players'][0]['appearance60']['config']['hair'],'bob');self.assertNotIn('appearance60',record['players'][1]);self.p['appearance60']['config']['hair']='long';self.assertEqual(record['players'][0]['appearance60']['config']['hair'],'bob')
