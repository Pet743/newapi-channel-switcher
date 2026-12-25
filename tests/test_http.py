import base64
import json
import os
import threading
import unittest
import urllib.request
import urllib.error
from http.server import ThreadingHTTPServer
from unittest.mock import Mock, patch
from src.app import Handler
from src.core import Channel, MemoryRepository

class DummyService:
    def __init__(self):
        self.repository=MemoryRepository([Channel(1,'sample',1,'GPT',1,1,key='secret',setting='proxy credentials')])
        self.repository.get_pricing_groups=Mock(return_value=['企业专属'])
        self.engine=Mock(lock=threading.Lock())
        self.store=self.Store()
        self.store.create_group=Mock(return_value={'id':1})
    class Store:
        def test_results(self):return {}

class TestHTTP(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{'ADMIN_USER':'root','ADMIN_PASSWORD':'test'});self.env.start();self.addCleanup(self.env.stop)
        self.server=ThreadingHTTPServer(('127.0.0.1',0),Handler);self.server.service=DummyService()
        threading.Thread(target=self.server.serve_forever,daemon=True).start();self.addCleanup(self.server.server_close);self.addCleanup(self.server.shutdown)
        self.base='http://127.0.0.1:'+str(self.server.server_port)
    def test_html_requires_auth(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:urllib.request.urlopen(self.base+'/')
        self.assertEqual(ctx.exception.code,401)
    def test_channels_export_no_secrets(self):
        req=urllib.request.Request(self.base+'/api/channels',headers={'Authorization':'Basic '+base64.b64encode(b'root:test').decode()})
        with urllib.request.urlopen(req) as r:body=r.read().decode()
        self.assertNotIn('secret',body);self.assertNotIn('credentials',body)
    def test_health(self):
        with urllib.request.urlopen(self.base+'/api/health') as r:self.assertTrue(json.load(r)['ok'])

    def test_pricing_groups_are_private_and_independent_of_channels(self):
        url=self.base+'/api/pricing-groups'
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(url)
        self.assertEqual(ctx.exception.code,401)
        request=urllib.request.Request(url,headers={'Authorization':'Basic '+base64.b64encode(b'root:test').decode()})
        with urllib.request.urlopen(request) as response:
            self.assertEqual(json.load(response),{'groups':['企业专属']})
        self.server.service.repository.get_pricing_groups.return_value=[]
        with urllib.request.urlopen(request) as response:
            self.assertEqual(json.load(response),{'groups':[]})

    def test_create_rechecks_pricing_groups(self):
        headers={'Authorization':'Basic '+base64.b64encode(b'root:test').decode(),'Content-Type':'application/json'}
        def create(target):
            data=json.dumps({'name':'test','newapi_group':target}).encode()
            return urllib.request.urlopen(urllib.request.Request(self.base+'/api/groups',data,headers))
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            create('GPT')
        self.assertEqual(ctx.exception.code,400)
        self.server.service.store.create_group.assert_not_called()
        with create('企业专属') as response:
            self.assertEqual(response.status,201)

if __name__=='__main__':unittest.main()
