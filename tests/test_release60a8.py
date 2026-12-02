import unittest,json
import memories60,main

class Release60A8(unittest.TestCase):
    def test_shared_export_excludes_all_letters_and_credentials(self):
        w={'owners':{'private-token':0},'profiles':{},'exploration':{'journal':[{'kind':'home','title':'共同回忆','at':100}]}}
        d=memories60.data(w);d['letters']=[{'title':'secret','text':'secret body'}];d['album']=[d['timeline'][0]]
        x=memories60.export_shared(w,101)
        self.assertEqual(x['timeline'][0]['source']['title'],'共同回忆');self.assertEqual(len(x['album']),1)
        self.assertNotIn('secret',json.dumps(x));self.assertNotIn('private-token',json.dumps(x));self.assertNotIn('letters',x)
    def test_export_is_snapshot_not_mutable_reference(self):
        w={'exploration':{'journal':[{'kind':'home','title':'old','at':100}]}}
        x=memories60.export_shared(w,101);memories60.data(w)['timeline'][0]['source']['title']='new'
        self.assertEqual(x['timeline'][0]['source']['title'],'old')
    def test_exact_origin_allowlist(self):
        self.assertTrue(main.origin_allowed(None,''));self.assertTrue(main.origin_allowed('https://game.example.com',' https://game.example.com, http://localhost:8000 '))
        for origin in (None,'null','https://game.example.com.evil.test','http://game.example.com'):
            self.assertFalse(main.origin_allowed(origin,'https://game.example.com'))

    def test_shared_projection_does_not_mutate_or_leak(self):
        w={'home56':{'pending':{'0':[{'title':'only A'}],'1':[{'title':'only B'}]},'gifts':{},'keepsakes':{}}}
        common={'activity':{'kind':'puzzle','symbols':['secret']},'homecoming':None,'world':{}}
        a=main.state({'world':w},0,100,common);b=main.state({'world':w},1,100,common)
        self.assertEqual(a['activity']['symbols'],['secret']);self.assertNotIn('symbols',b['activity'])
        self.assertEqual(common['activity']['symbols'],['secret']);self.assertIsNone(common['homecoming'])
        self.assertEqual(a['homecoming']['pending'][0]['title'],'only A');self.assertEqual(b['homecoming']['pending'][0]['title'],'only B')
