import unittest
import companionship as c
class MailTests(unittest.TestCase):
 def setUp(self):self.a={'id':0,'name':'A'};self.b={'id':1,'name':'B'};self.r={'world':{'coins':10},'players':{'a':self.a}}
 def test_offline_gift_and_read(self):
  self.assertIn('离线',c.mail(self.r,self.a,{'action':'send','text':'想你','gift':'shell'},100));item=self.r['world']['mail42'][0];self.assertEqual((item['to'],item['gift'],item['read']),(1,'shell',False));self.assertIn('没有',c.mail(self.r,self.a,{'action':'read','id':item['id']},102));c.mail(self.r,self.b,{'action':'read','id':item['id']},102);self.assertTrue(item['read']);self.assertEqual(self.r['world']['coins'],10)
 def test_invalid_and_cooldown(self):
  for m in [{'text':' '*10},{'text':'a'*161},{'gift':'unknown'},{'text':[]}]:self.assertNotIn('寄出',c.mail(self.r,self.a,{'action':'send',**m},100));self.assertEqual(self.r['world']['mail42'],[])
  c.mail(self.r,self.a,{'action':'send','gift':'star'},100);self.assertIn('稍后',c.mail(self.r,self.a,{'action':'send','gift':'star'},101));self.assertEqual(len(self.r['world']['mail42']),1)
 def test_retention_does_not_drop_unread(self):
  self.r['world']['mail42']=[{'read':False,'id':str(i)} for i in range(60)];self.assertIn('已满',c.mail(self.r,self.a,{'action':'send','gift':'flower'},100));self.r['world']['mail42'][4]['read']=True;c.mail(self.r,self.a,{'action':'send','gift':'flower'},100);self.assertEqual(len(self.r['world']['mail42']),60);self.assertNotIn('4',[v['id'] for v in self.r['world']['mail42']])
