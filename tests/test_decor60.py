import unittest,json,copy
import activities,decor60,house60,life,collections58

class Decor60(unittest.TestCase):
    def setUp(self):
        self.w=activities.migrate({'coins':30,'materials':15,'interior':[{'item':'sofa','slot':0,'pos':[420,350]},{'item':'rug','slot':1,'pos':[600,350],'starter':True}]})
        self.a={'id':0,'name':'A','scene':'interior','x':575,'y':505};self.b={'id':1,'name':'B','scene':'interior','x':625,'y':505};self.r={'world':self.w,'players':{'a':self.a,'b':self.b}};self.t=100
        house60.handle(self.r,self.a,{'action':'expand','room':'bedroom','revision':0},1)
        house60.handle(self.r,self.a,{'action':'expand','room':'kitchen60','revision':1},2)
    def act(self,action,p=None,**kw):
        p=p or self.a;key=p['scene'];q=decor60.room_data(self.w,key);d=decor60.data(self.w);self.t+=1
        return decor60.handle(self.r,p,{'room':key,'action':action,'revision':q['revision'],'storageRevision':d['revision'],**kw},self.t)
    def test_finishes_independent_and_stale(self):
        self.assertTrue(self.act('finish',part='floor',value='walnut')[0]);self.assertFalse(self.act('finish',part='wall',value='sage',revision=0)[0]);self.assertFalse(self.act('finish',part=[],value='sage')[0]);self.assertFalse(self.act('finish',part='wall',value=[])[0]);self.a.update(scene='bedroom',x=600,y=445);self.assertTrue(self.act('finish',part='curtain',value='rose')[0]);self.assertEqual(life.design_data(self.w)['finishes'],{'floor':'walnut'});self.assertEqual(house60.room(self.w,'bedroom')['finishes'],{'curtain':'rose'})
    def test_storage_cross_room_no_cost(self):
        self.assertTrue(self.act('rotate',slot=1)[0]);self.assertTrue(self.act('pack',slot=1)[0]);stored=decor60.data(self.w)['storage'][0];self.assertTrue(stored['starter']);self.assertEqual(stored['rotation'],90);self.assertEqual(len(self.w['interior']),1);self.a.update(scene='bedroom',x=600,y=445);self.assertTrue(self.act('unpack',id=stored['id'],x=800,y=400)[0]);f=house60.pieces(self.w,'bedroom')[-1];self.assertEqual((f['rotation'],f['starter']), (90,True));self.assertEqual((self.w['coins'],self.w['materials']),(30,15));self.assertFalse(self.act('unpack',id=stored['id'],x=750,y=400)[0]);self.assertEqual(decor60.data(self.w)['storage'],[])
    def test_storage_stale_and_atomic_collision(self):
        self.assertTrue(self.act('pack',slot=0)[0]);self.assertFalse(self.act('pack',slot=1,storageRevision=0)[0]);self.a.update(scene='bedroom',x=600,y=445);before=copy.deepcopy(self.w);self.assertFalse(self.act('unpack',id=1,x=470,y=300)[0]);self.assertEqual(before,self.w);self.assertFalse(self.act('unpack',id=True,x=800,y=400)[0]);self.assertTrue(self.act('unpack',id=1,x=800,y=400)[0]);self.assertEqual(decor60.data(self.w)['storage'],[])
    def test_permission_and_pose(self):
        self.assertFalse(self.act('finish',room='bedroom',part='wall',value='rose')[0]);self.r['bond']={'mode':'hand'};self.assertFalse(self.act('pack',slot=0)[0]);self.r.pop('bond');self.a.update(x=420,y=390);self.assertIn('坐下',life.furniture_pose(self.r,self.a,self.w['interior'][0],99));self.a.update(x=575,y=505);self.assertTrue(self.act('rotate',slot=0)[0]);self.assertNotIn('lifePose',self.a);self.a.update(x=380,y=350);self.assertIn('坐下',life.furniture_pose(self.r,self.a,self.w['interior'][0],103));self.assertEqual(self.a['x'],388)
    def test_new_furniture_collection_reload(self):
        self.a.update(scene='bedroom',x=600,y=445);self.assertTrue(house60.handle(self.r,self.a,{'room':'bedroom','action':'place','revision':0,'item':'doublebed','x':800,'y':350},5)[0]);collections58.sync(self.w);self.assertIn('furniture_doublebed',self.w['collection58']['owned']);slot=house60.pieces(self.w,'bedroom')[-1]['slot'];self.assertTrue(self.act('pack',slot=slot)[0]);self.assertTrue(self.act('finish',part='style',value='oak')[0]);w=json.loads(json.dumps(self.w));self.assertEqual(w['decor60'],self.w['decor60']);self.assertEqual(w['house60'],self.w['house60'])
    def test_full_storage(self):
        life.design_data(self.w);d=decor60.data(self.w);d['storage']=[{'id':i,'item':'sofa'} for i in range(1,46)];d['next_id']=46;before=copy.deepcopy(self.w);self.assertFalse(self.act('pack',slot=0)[0]);self.assertEqual(before,self.w)

    def test_style_gate_and_old_theme(self):
        self.assertFalse(self.act('finish',part='style',value='ocean')[0]);self.w.setdefault('collection58',{})['owned']={'style_ocean':{'at':None,'by':None}};self.assertTrue(self.act('finish',part='style',value='ocean')[0]);self.assertEqual(life.design_data(self.w)['theme'],'classic');self.assertTrue(self.act('finish',part='style',value='inherit')[0])
    def test_room_capacity_and_partner_notes(self):
        self.assertTrue(self.act('pack',slot=1)[0]);self.assertTrue(any('收纳' in q['title'] for q in __import__('homecoming').snapshot(self.w,1)['pending']));self.a.update(scene='bedroom',x=600,y=445);q=house60.room(self.w,'bedroom');q['furniture']=[{'item':'rug','slot':i,'pos':[350+i*10,260]} for i in range(15)];self.assertFalse(self.act('unpack',id=1,x=800,y=400)[0]);self.assertEqual(len(decor60.data(self.w)['storage']),1)
