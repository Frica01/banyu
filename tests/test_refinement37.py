import unittest, math
import atmosphere, navigation, exploration, town, life, main
from activities import migrate

class RefinementTests(unittest.TestCase):
    def test_five_minute_cycle(self):
        self.assertEqual(atmosphere.DAY,300)
        for offset,h,phase in [(0,0,'night'),(75,6,'dawn'),(150,12,'day'),(225,18,'dusk'),(300,0,'night')]:
            a=atmosphere.clock(2400+offset);self.assertEqual(a['hour'],h);self.assertEqual(a['phase'],phase);self.assertEqual(a['dayDuration'],300)
        self.assertEqual(atmosphere.clock(2699.9)['day']+1,atmosphere.clock(2700)['day'])
    def test_weather_independent(self):
        self.assertEqual(atmosphere.WEATHER,240)
        self.assertEqual(atmosphere.clock(2400)['weatherUntil'],2640)
    def test_geometry_snapshot_and_dynamic_furniture(self):
        w=migrate({'bridge':0,'coins':0,'materials':0,'plants':[],'furniture':[]});w['bridge']=0
        r={'world':w};g=navigation.geometry(r)
        self.assertIn([575,310,625,370],g['home']['rects']);self.assertEqual(g['sea']['circles'][0],(540,265,110));self.assertEqual(g['island']['polygon'],exploration.ISLAND_OUTLINE)
        w['bridge']=1;w['interior']=[{'slot':0,'item':'sofa'},{'slot':1,'item':'rug'}];r['voyage33']={'island':'moon'}
        g=navigation.geometry(r);self.assertEqual(len(g['home']['rects']),1);self.assertEqual(g['interior']['circles'],[(420,270,30)]);self.assertEqual(g['island']['circles'][0],(475,245,57))
