import unittest
from unittest.mock import Mock
from deploy import wait_healthy

class DeployHealth(unittest.TestCase):
    def state(self,health,status='running'):
        return {'Status':status,'Health':{'Status':health}}
    def timer(self):
        t=[0.]
        return lambda:t[0],lambda n:t.__setitem__(0,t[0]+n)
    def test_starting_then_healthy(self):
        read=Mock(side_effect=[self.state('starting'),self.state('healthy')]);clock,sleep=self.timer()
        wait_healthy(read,clock=clock,sleep=sleep);self.assertEqual(read.call_count,2)
    def test_unhealthy(self):
        with self.assertRaisesRegex(RuntimeError,'unhealthy'):wait_healthy(lambda:self.state('unhealthy'))
    def test_exited(self):
        with self.assertRaisesRegex(RuntimeError,'exited'):wait_healthy(lambda:self.state('starting','exited'))
    def test_timeout(self):
        clock,sleep=self.timer()
        with self.assertRaisesRegex(RuntimeError,'timeout'):wait_healthy(lambda:self.state('starting'),timeout=3,clock=clock,sleep=sleep)
        self.assertEqual(clock(),3)
    def test_missing_healthcheck(self):
        with self.assertRaisesRegex(RuntimeError,'no healthcheck'):wait_healthy(lambda:{'Status':'running'})
