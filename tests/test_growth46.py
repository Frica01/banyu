import unittest
from unittest.mock import patch
import adventure, combat, life, main, navigation
from activities import migrate

class Growth46(unittest.TestCase):
    def setUp(self):
        self.p=[dict(id=i,name=str(i),scene='home',x=330+i*30,y=310) for i in range(2)]
        self.w=migrate({'coins':100,'materials':20})
        self.r={'players':dict(enumerate(self.p)),'world':self.w,'activity':None,'race':None}
    def gear(self, names):
        pr=adventure.profile(self.w,0)
        for i,(slot,name) in enumerate(zip(adventure.SLOTS,names)):
            pr['items'].append(dict(id=str(i),slot=slot,name=name,rarity='rare',stats={'attack':2}))
            pr['equipped'][slot]=str(i)
        return pr
    def test_legacy_sets_and_unequip(self):
        pr=self.gear(adventure.SETS['relic'][1]);self.assertEqual(adventure.stats(self.w,0,'ranger'),dict(attack=9,hp=12,heal=0))
        self.assertTrue(adventure.manage(self.r,self.p[0],dict(type='combat_unequip',item='2')));self.assertEqual(adventure.stats(self.w,0,'ranger'),dict(attack=7,hp=0,heal=0))
        self.assertTrue(adventure.manage(self.r,self.p[0],dict(type='combat_unequip',item='1')));self.assertEqual(adventure.stats(self.w,0,'ranger'),dict(attack=2,hp=0,heal=0))
    def test_all_set_thresholds_and_mixed(self):
        for key,expected in [('star',dict(attack=0,hp=12,heal=5)),('tide',dict(attack=3,hp=0,heal=4))]:
            self.w.pop('adventureProfiles',None);pr=self.gear(adventure.SETS[key][1]);self.assertEqual(adventure.set_bonuses(pr),expected)
        pr['items'][0]['name']='遗迹兵器';self.assertEqual(adventure.set_bonuses(pr),dict(attack=0,hp=0,heal=4))
        pr['equipped'].clear();self.assertEqual(adventure.set_bonuses(pr),dict(attack=0,hp=0,heal=0))
    def test_set_applies_to_actors_and_owner_only(self):
        self.gear(adventure.SETS['relic'][1]);self.assertFalse(adventure.manage(self.r,self.p[1],dict(type='combat_equip',item='0')))
        combat.start(self.r,'dungeon',100,difficulty='normal');g=self.r['combat'];self.assertEqual(g['actors']['0']['bonus']['attack'],9);self.assertEqual(g['actors']['0']['bonus']['hp'],12);self.assertEqual(g['actors']['1']['bonus']['attack'],0)
    def test_random_variants_room_progression_and_spawn_clear(self):
        for variant in range(3):
            for layout in range(3):
                self.r['combat']=None
                with patch('combat.random.randrange',side_effect=[variant,layout]):combat.start(self.r,'dungeon',100,difficulty='normal',route='random')
                g=self.r['combat'];a=g['adventure'];self.assertEqual(a['variant'],variant);self.assertEqual(a['route'],[n for n,_ in adventure.ROUTES[variant]])
                for i,(name,kind) in enumerate(adventure.ROUTES[variant]):
                    self.assertEqual((a['index'],a['name'],a['kind']),(i,name,kind))
                    for e in [*g['actors'].values(),*g['enemies']]:self.assertTrue(combat.clear_point(g,e['x'],e['y'],combat.body_radius(e)),(variant,layout,i,e))
                    if kind=='elite' and variant:self.assertEqual(sum(e['breed']==('runner' if variant==1 else 'caster') for e in g['enemies']),4 if variant==1 else 3)
                    g['enemies']=[];adventure.update(g)
                    if i<3:
                        for actor in g['actors'].values():actor.update(x=500,y=120)
                        self.assertTrue(adventure.confirm(g,0,i,101+i));self.assertTrue(adventure.confirm(g,1,i,101+i))
                self.assertFalse(adventure.confirm(g,0,3,110))
    def test_route_invitation_immutable(self):
        self.assertEqual(main.invite_action(self.r,self.p[0],dict(type='combat_start',mode='dungeon',difficulty='normal',route='bogus'),100),'未知远征路线')
        main.invite_action(self.r,self.p[0],dict(type='combat_start',mode='dungeon',difficulty='normal',route='random'),100)
        main.invite_action(self.r,self.p[1],dict(type='combat_start',mode='dungeon',difficulty='normal',route='standard'),101)
        self.assertEqual(self.r['invite']['route'],'random')
    def test_new_furniture_positions_and_collision(self):
        self.assertEqual(life.SLOTS[:9],[(x,y) for y in (270,350,430) for x in (420,600,780)])
        self.assertEqual(len(set(life.SLOTS)),15)
        self.p[0].update(scene='interior',x=510,y=315);self.p[1].update(scene='interior',x=510,y=270)
        m={'action':'place','slot':9,'item':'sofa'}
        self.assertIn('让开',life.handle(self.r,self.p[0],m,100));self.p[1].update(x=850,y=500)
        self.assertIn('布置',life.handle(self.r,self.p[0],m,101));self.assertFalse(life.walkable(self.w,510,270));self.assertIn((510,270,30),navigation.geometry(self.r)['interior']['circles'])
        self.assertEqual(self.w['coins'],97);self.assertEqual(self.w['materials'],19)
        self.p[0].update(x=550,y=310);self.assertIn('移动',life.handle(self.r,self.p[0],{'action':'move','source':9,'slot':11},102));self.assertTrue(life.walkable(self.w,510,270));self.assertFalse(life.walkable(self.w,510,350))
        self.assertIn('回收',life.handle(self.r,self.p[0],{'action':'remove','slot':11},103));self.assertEqual(self.w['coins'],100)
    def test_interior_entry_when_old_slot_occupied(self):
        self.w['interior']=[{'slot':7,'item':'sofa'}];p=self.p[0];p.update(x=360,y=245)
        self.assertIn('抵达',navigation.change(self.r,p,'interior',100,main.walkable));self.assertTrue(life.walkable(self.w,p['x'],p['y']))
