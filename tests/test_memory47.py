import unittest
import companionship as c
import exploration

class MemoriesTests(unittest.TestCase):
    def setUp(self):
        self.r={'world':{'coins':17,'materials':4},'players':{}};self.a={'id':0,'name':'A'};self.b={'id':1,'name':'B'}
    @property
    def d(self):return c.memory_data(self.r['world'])
    def act(self,p,kind,action,t=100,**kw):return c.memory(self.r,p,dict(kind=kind,action=action,**kw),t)
    def add(self,kind='notes',**kw):
        self.act(self.a,kind,'add',title='海边见',text='一起出发',**kw);return self.d[kind][-1]
    def test_old_save_and_offline_note(self):
        n=self.add();self.assertEqual(n['by'],0);self.assertEqual(n['text'],'一起出发');self.assertEqual(self.r['world']['coins'],17);self.assertEqual(self.r['world']['materials'],4)
    def test_author_only_and_edit(self):
        n=self.add();self.assertIn('只能',self.act(self.b,'notes','edit',id=n['id'],title='X'));self.assertIn('只能',self.act(self.b,'notes','remove',id=n['id']));self.act(self.a,'notes','edit',id=n['id'],title='改过',text='');self.assertEqual(n['title'],'改过');self.act(self.a,'notes','remove',id=n['id']);self.assertEqual(self.d['notes'],[])
    def test_pin_validated_and_survives_journal_rotation(self):
        exploration.record(self.r['world'],'island','第一次远航',100,scene='island');entry=exploration.data(self.r['world'])['journal'][0];self.assertIn('不存在',self.act(self.a,'notes','pin',source={'title':'伪造'}));self.act(self.a,'notes','pin',source=entry);self.assertIn('已收藏',self.act(self.b,'notes','pin',source=entry));
        for i in range(81):exploration.record(self.r['world'],'fish',str(i),101+i)
        self.assertEqual(self.d['notes'][0]['source'],entry);self.assertNotIn(entry,exploration.data(self.r['world'])['journal'])
    def test_real_calendar_dates(self):
        for value in ['2025-02-29','2026-2-1','20260201',[], '2026-13-01']:
            self.assertIn('有效',self.act(self.a,'dates','add',title='纪念日',date=value))
        n=self.add('dates',date='2024-02-29');self.assertEqual(n['date'],'2024-02-29')
    def test_wish_two_distinct_people_and_idempotence(self):
        n=self.add('wishes');key=n['id'];self.act(self.a,'wishes','wish',id=key,value=True);self.act(self.a,'wishes','wish',id=key,value=True);self.assertEqual(n['done'],[0]);self.assertNotIn('completed',n);self.act(self.a,'wishes','wish',id=key,value=False);self.assertEqual(n['done'],[]);self.act(self.b,'wishes','wish',id=key,value=True);self.act(self.a,'wishes','wish',t=105,id=key,value=True);self.assertEqual(n['completed'],105);self.act(self.b,'wishes','wish',id=key,value=True);self.assertEqual(len(exploration.data(self.r['world'])['journal']),1);self.assertIn('保留',self.act(self.a,'wishes','edit',id=key,title='改'))
    def test_edit_resets_prior_approval(self):
        n=self.add('wishes');self.act(self.b,'wishes','wish',id=n['id'],value=True);self.act(self.a,'wishes','edit',id=n['id'],title='新愿望');self.assertEqual(n['done'],[])
    def test_hearts_are_independent_and_idempotent(self):
        n=self.add();self.act(self.a,'notes','heart',id=n['id'],value=True);self.act(self.a,'notes','heart',id=n['id'],value=True);self.act(self.b,'notes','heart',id=n['id'],value=True);self.assertEqual(sorted(n['hearts']),[0,1]);self.act(self.a,'notes','heart',id=n['id'],value=False);self.assertEqual(n['hearts'],[1])
    def test_mood_ownership_and_validation(self):
        self.act(self.a,'moods','mood',mood='miss',text='想一起去远方');self.act(self.b,'moods','mood',mood='happy',text='');self.act(self.a,'moods','clear_mood',slot=1);self.assertNotIn('0',self.d['moods']);self.assertEqual(self.d['moods']['1']['mood'],'happy');self.assertIn('无效',self.act(self.a,'moods','mood',mood='unknown'))
    def test_limits_busy_and_input_validation(self):
        self.assertIn('标题',self.act(self.a,'notes','add',title='x'*41));self.assertIn('标题',self.act(self.a,'notes','add',title='x',text=[]));self.d['notes']=[{'id':str(i)} for i in range(60)];self.assertIn('已满',self.act(self.a,'notes','add',title='x'));self.r['combat']={ 'phase':'playing' };self.assertIn('结束',self.act(self.a,'moods','mood',mood='miss'))
