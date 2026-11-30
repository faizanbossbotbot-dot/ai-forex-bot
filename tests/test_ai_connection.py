import os, unittest
from unittest.mock import patch, Mock
import pytest
pytest.importorskip("flask", reason="Flask runtime dependency is not installed in this build environment")
import app as app_module

class APITest(unittest.TestCase):
 def setUp(self):
  self.client=app_module.app.test_client()
  os.environ['AI_API_KEY']='test-only-dummy-key'
  os.environ['AI_BASE_URL']='https://example.invalid/v1'
  os.environ['AI_MODEL']='dummy-model'
 def tearDown(self):
  for k in ('AI_API_KEY','AI_BASE_URL','AI_MODEL'): os.environ.pop(k,None)
 @patch('requests.post')
 def test_success(self,mock_post):
  mock_post.return_value=Mock(status_code=200,json=lambda:{'choices':[{'message':{'content':'CONNECTION_OK'}}]},raise_for_status=lambda:None)
  r=self.client.post('/api/ai-test',json={})
  self.assertEqual(r.status_code,200);self.assertTrue(r.json['ok'])
 @patch('requests.post')
 def test_auth_rejected(self,mock_post):
  mock_post.return_value=Mock(status_code=401)
  r=self.client.post('/api/ai-test',json={})
  self.assertEqual(r.status_code,502);self.assertIn('rejected',r.json['error'])
 @patch('requests.post')
 def test_timeout(self,mock_post):
  import requests
  mock_post.side_effect=requests.exceptions.Timeout()
  r=self.client.post('/api/ai-test',json={})
  self.assertEqual(r.status_code,502);self.assertIn('timed out',r.json['error'])
 @patch('requests.post')
 def test_quota(self,mock_post):
  mock_post.return_value=Mock(status_code=429)
  r=self.client.post('/api/ai-test',json={})
  self.assertEqual(r.status_code,502);self.assertIn('quota',r.json['error'])
if __name__=='__main__': unittest.main()
