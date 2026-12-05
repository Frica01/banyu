import unittest,json
from unittest.mock import patch
import memories60 as m, exploration, main

T=1796170000
class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.w={};self.a={'id':0,'name':'阿一','scene':'interior'};self.b={'id':1,'name':'阿二','scene':'yard60'};self.r={'world':self.w,'players':{'a':self.a,'b':self.b}}
    def act(self,p,action,**kw):return m.handle(self.r,p,dict(action=action,**kw),T)
    def test_migrate_no_fake_history(self):
        self.w['exploration']={'journal':[{'kind':'home','title':'种花','at':T-100}]};self.w['dates57']={'album':[{'id':'a','title':'约会','at':T-200,'players':[]}]}
        self.assertEqual([e['source']['title'] for e in m.data(self.w)['timeline']],['约会','种花']);self.assertEqual(len(m.data(self.w)['timeline']),2)
    def test_record_survives_journal_trim(self):
        for i in range(95):exploration.record(self.w,'home','采花',T+i)
        self.assertEqual(len(self.w['exploration']['journal']),80);self.assertEqual(len(m.data(self.w)['timeline']),95)
        self.assertEqual(m.view(self.w,0,{'page':1},T)['items'][0]['id'],75)
    def test_date_card_snapshot(self):
        c={'id':'c','title':'约会','at':T,'players':[{'name':'A'}]};self.w['dates57']={'album':[c]};exploration.record(self.w,'date','约会',T,date_id='c');c['players'][0]['name']='changed'
        self.assertEqual(len(m.data(self.w)['timeline']),1);self.assertEqual(m.data(self.w)['timeline'][0]['card']['players'][0]['name'],'A')
    def test_moment_context_and_author(self):
        self.assertTrue(self.act(self.a,'moment',title='今天',text='晚餐',player=1,scene='fake')[0]);s=m.data(self.w)['timeline'][0]['source'];self.assertEqual(s['player'],0);self.assertEqual(s['scene'],'interior');self.assertEqual(s['present'],[{'id':0,'name':'阿一'}]);self.assertFalse(self.act(self.b,'remove',id=1,confirm=True)[0]);self.assertTrue(self.act(self.a,'remove',id=1,confirm=True)[0])
    def test_album_cover_and_no_duplicate(self):
        exploration.record(self.w,'pet','小猫',T);self.assertTrue(self.act(self.b,'pin',id=1)[0]);self.assertFalse(self.act(self.a,'pin',id=1)[0]);self.assertTrue(self.act(self.b,'cover',value='sea')[0]);self.assertTrue(self.act(self.a,'unpin',id=1)[0]);self.assertEqual(len(m.data(self.w)['timeline']),1)
    def test_sealed_letter_privacy(self):
        self.assertTrue(self.act(self.a,'letter',title='秘密标题',text='秘密正文',open_at=T+10)[0]);d=m.data(self.w);key=d['letters'][0]['id'];p=m.view(self.w,1,{'tab':'letters'},T);self.assertNotIn('秘密',json.dumps(p,ensure_ascii=False));self.assertFalse(self.act(self.b,'open',id=key)[0]);self.assertFalse(m.handle(self.r,self.a,{'action':'open','id':key},T+11)[0]);self.assertNotIn('title',m.view(self.w,1,{'tab':'letters'},T+11)['items'][0]);self.assertTrue(m.handle(self.r,self.b,{'action':'open','id':key},T+11)[0]);self.assertEqual(m.view(self.w,1,{'tab':'letters'},T+11)['items'][0]['text'],'秘密正文')
    def test_filters_and_year_review(self):
        exploration.record(self.w,'home','去年',T-366*86400);exploration.record(self.w,'pet','今年',T);self.assertEqual(m.view(self.w,0,{'group':'pet'},T)['total'],1);self.assertEqual(m.view(self.w,0,{'tab':'review','year':m.year(T)},T)['counts'],{'pet':1});self.assertIsNone(m.view(self.w,0,{'page':-1},T));self.assertIsNone(m.view(self.w,0,{'group':[]},T))
    def test_limits_no_eviction(self):
        with patch.object(m,'LIMIT',2):
            for i in range(3):exploration.record(self.w,'home',str(i),T+i)
            self.assertEqual([v['source']['title'] for v in m.data(self.w)['timeline']],['0','1']);self.assertTrue(m.summary(self.w)['full']);self.assertFalse(self.act(self.a,'moment',title='满了')[0])
    def test_validation(self):
        for title,body,at in [('','x',T+1),('x','',T+1),('x','x',T-1),('x','x',True),('x','x',T+3661*86400)]:self.assertFalse(self.act(self.a,'letter',title=title,text=body,open_at=at)[0])
        self.assertFalse(self.act(self.a,'moment',title='a'*41)[0]);self.assertFalse(self.act(self.a,'cover',value=[])[0])

    def test_island_season_new_records_only(self):
        from copy import deepcopy
        from atmosphere import DAY,SEASON_DAYS,SEASONS
        self.w['exploration']={'journal':[{'kind':'home','title':'旧日','at':T-100}]}
        self.w['dates57']={'album':[{'id':'legacy','title':'旧约会','at':T-200,'players':[]}]}
        old=deepcopy(m.data(self.w)['timeline'])
        self.assertTrue(all('islandSeason' not in e['source'] for e in old))
        for i,season in enumerate(SEASONS):
            t=(100000*4+i)*SEASON_DAYS*DAY
            exploration.record(self.w,'home',season,t)
            self.assertEqual(m.data(self.w)['timeline'][-1]['source']['islandSeason'],season)
            self.assertEqual(m.view(self.w,0,{'season':season},t)['total'],1)
        self.assertEqual(m.data(self.w)['timeline'][:2],old)
        self.assertEqual(m.view(self.w,1,{'season':'unknown'},T)['total'],2)
        self.assertEqual(m.view(self.w,0,{},T)['total'],6)
        for bad in ([],{},None,'rain','SPRING'):
            self.assertIsNone(m.view(self.w,0,{'season':bad},T))
        self.assertEqual(m.view(self.w,0,{'tab':'review','year':m.year(t)},t)['seasonCounts'],dict.fromkeys(SEASONS,1))

    def test_moment_season_authority_pin_export_and_privacy(self):
        from copy import deepcopy
        from atmosphere import SEASONS,DAY,SEASON_DAYS
        t=100000*4*DAY*SEASON_DAYS
        self.b['scene']='interior'
        self.assertTrue(m.handle(self.r,self.a,{'action':'moment','title':'一起看海','text':'晚安','islandSeason':'winter'},t)[0])
        d=m.data(self.w);entry=deepcopy(d['timeline'][0])
        self.assertEqual(entry['source']['islandSeason'],'spring')
        self.assertEqual(len(entry['source']['present']),2)
        self.assertTrue(self.act(self.b,'pin',id=entry['id'])[0])
        self.assertEqual(m.view(self.w,1,{'tab':'album','season':'spring'},t+3*DAY*SEASON_DAYS)['items'],[entry])
        self.assertEqual(m.view(self.w,0,{'tab':'album','season':'winter'},t)['total'],0)
        self.assertTrue(self.act(self.a,'letter',title='绝密信件',text='绝密正文',open_at=T+100)[0])
        exported=m.export_shared(self.w,T)
        self.assertEqual(exported['timeline'],[entry]);self.assertEqual(exported['album'],[entry])
        self.assertNotIn('绝密',json.dumps(exported,ensure_ascii=False))
        self.assertNotIn('islandSeason',d['letters'][0])
        self.assertNotIn('绝密',json.dumps(m.view(self.w,1,{'tab':'letters'},T),ensure_ascii=False))
        self.assertEqual(m.view(self.w,1,{'season':'spring'},t)['items'],[entry])

    def test_date_first_archive_explicit_evidence_only(self):
        self.w['dates57']={'album':[{'id':'a','title':'新约会','at':T,'players':[],'islandSeason':m.island_season(T)}]}
        exploration.record(self.w,'date','新约会',T,date_id='a')
        timeline=m.data(self.w)['timeline']
        self.assertEqual(len(timeline),1)
        self.assertEqual(timeline[0]['source']['islandSeason'],m.island_season(T))
        self.assertEqual(timeline[0]['card']['islandSeason'],m.island_season(T))
