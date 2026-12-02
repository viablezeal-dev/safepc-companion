import unittest
from scam_check import inspect_message
from health import interpret, UNKNOWN

class ScamTests(unittest.TestCase):
    def test_ordinary(self): self.assertEqual(inspect_message('Lunch tomorrow?'), [])
    def test_pressure(self): self.assertTrue(inspect_message('Urgent! Pay with gift cards immediately.'))
    def test_remote(self): self.assertTrue(any('Remote access' in s for s in inspect_message('Install AnyDesk')))
    def test_disguised_link(self): self.assertTrue(any('disguise' in s for s in inspect_message('https://bank.example@other.example/')))
    def test_malformed_link(self): self.assertTrue(inspect_message('https://[broken'))
    def test_shortener(self): self.assertTrue(any('shortened' in s for s in inspect_message('https://bit.ly/example')))
    def test_http(self): self.assertTrue(any('HTTP' in s for s in inspect_message('http://example.test')))

class HealthTests(unittest.TestCase):
    def test_missing(self): self.assertTrue(all(v == UNKNOWN for v in interpret(None, None).values()))
    def test_incomplete(self): self.assertEqual(interpret({}, [{'Name':'Public','Enabled':True}])['Windows Firewall profiles'], UNKNOWN)
    def test_enabled(self): self.assertEqual(interpret({'RealTimeProtectionEnabled':True}, [{'Name': n,'Enabled':True} for n in ('Domain','Private','Public')])['Windows Firewall profiles'], 'Enabled for all three profiles')
    def test_disabled(self): self.assertIn('Disabled', interpret({'RealTimeProtectionEnabled':False}, None)['Microsoft Defender real-time protection'])
    def test_firewall_disabled(self): self.assertIn('disabled', interpret({}, [{'Name':n, 'Enabled':n!='Public'} for n in ('Domain','Private','Public')])['Windows Firewall profiles'])

if __name__ == '__main__': unittest.main()
