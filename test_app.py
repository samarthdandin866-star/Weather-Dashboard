import unittest, tempfile, threading, http.cookiejar, urllib.request, urllib.error
from pathlib import Path
from urllib.parse import urlencode
import server
from common import database,today,ValidationError
from datetime import date,timedelta

class HttpTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'test.db'
        self.httpd=server.create_server(server.ROOT,server.route,server.initialize,0,self.path)
        self.thread=threading.Thread(target=self.httpd.serve_forever,daemon=True);self.thread.start()
        self.url='http://127.0.0.1:'+str(self.httpd.server_port)
        self.client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def tearDown(self):
        self.httpd.shutdown();self.httpd.server_close();self.thread.join();self.tmp.cleanup()
    def get(self,path='/',client=None):
        with (client or self.client).open(self.url+path) as response:
            self.assertEqual(response.status,200);return response.read().decode()
    def post(self,path,data,client=None):
        req=urllib.request.Request(self.url+path,data=urlencode(data).encode(),headers={'Content-Type':'application/x-www-form-urlencoded'})
        with (client or self.client).open(req) as response:
            self.assertEqual(response.status,200);return response.read().decode()
from unittest.mock import patch

class WeatherTests(HttpTest):
    def test_home_and_demo(self):
        self.assertIn('Check weather for any city.',self.get())
        page=self.get('/?demo=1')
        self.assertIn('OFFLINE DEMO',page);self.assertIn('24.6°C',page);self.assertIn('5-day forecast',page)
        self.assertIn('Not current weather',page)
    def test_api_matching_and_render(self):
        loc,data=server.demo_data()
        fixture={'results':[{'id':123,'name':'Dharwad','admin1':'Karnataka','country':'India','latitude':15.46,'longitude':75.0}]}
        def fake(endpoint,params):
            if endpoint==server.GEOCODE:
                self.assertEqual(params['name'],'Dharwad');return fixture
            self.assertEqual(endpoint,server.FORECAST);self.assertEqual(params['latitude'],15.46)
            self.assertEqual(params['timezone'],'auto');return data
        with patch.object(server,'get_json',side_effect=fake):
            page=self.get('/?q=Dharwad')
            self.assertIn('Dharwad, Karnataka, India',page);self.assertIn('24.6°C',page)
            self.assertIn('Open-Meteo',page);self.assertNotIn('OFFLINE DEMO',page)
    def test_no_location(self):
        with patch.object(server,'get_json',return_value={}):
            self.assertIn('No matching city found',self.get('/?q=unknown'))
    def test_network_error(self):
        with patch.object(server,'get_json',side_effect=server.WeatherError('Weather service unavailable.')):
            body=self.get('/?q=Dharwad');self.assertIn('Weather service unavailable',body);self.assertIn('Open offline demo',body)
    def test_validation_and_codes(self):
        self.assertIn('Enter a city name',self.get('/?q=x'))
        self.assertEqual(server.condition(95)[0],'Thunderstorm')
        self.assertEqual(server.metric(None),'—')
    def test_browser_origin_policy(self):
        # Browsers send their origin for normal same-origin navigation form POSTs
        # with Referrer-Policy: same-origin; the old no-referrer header sent null.
        with self.client.open(self.url+'/') as response:
            self.assertEqual(response.headers.get('Referrer-Policy'),'same-origin')
            self.assertIn('portfolio_session_'+str(self.httpd.server_port)+'=',response.headers.get('Set-Cookie',''))
        for asset,ctype in [('/static/style.css','text/css'),('/static/app.js','application/javascript')]:
            with self.client.open(self.url+asset) as response:
                self.assertEqual(response.headers.get_content_type(),ctype)
        body=urlencode({}).encode()
        for origin,site in [('null','same-origin'),('https://example.invalid','cross-site'),(self.url,'same-site')]:
            request=urllib.request.Request(self.url+'/unused',data=body,headers={'Content-Type':'application/x-www-form-urlencoded','Origin':origin,'Sec-Fetch-Site':site})
            with self.assertRaises(urllib.error.HTTPError) as error:
                self.client.open(request)
            self.assertEqual(error.exception.code,403)
if __name__=='__main__':unittest.main()
