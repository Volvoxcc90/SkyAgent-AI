import unittest
from unittest.mock import patch
from agent_core import LocalAPI, parse_response, validate_action, describe

class CoreTests(unittest.TestCase):
    def test_plain(self): self.assertEqual(parse_response('Привет'),('Привет',None))
    def test_folder(self):
        reply,action=parse_response('{"reply":"Создать?","action":{"name":"create_desktop_folder","args":{"name":"Тест 1"}}}')
        self.assertEqual(reply,'Создать?'); self.assertEqual(action['args']['name'],'Тест 1')
        self.assertIn('Тест 1',describe(action))
    def test_fenced(self): self.assertEqual(parse_response('```json\n{"reply":"ОК"}\n```'),('ОК',None))
    def test_think(self): self.assertEqual(parse_response('<think>reason</think>\n{"reply":"ОК"}'),('ОК',None))
    def test_bad_folder(self):
        for value in ['..','../secret','C:\\data','AUX.txt','COM1.foo','x.','x ', 'a/b','']:
            with self.subTest(value=value), self.assertRaises(ValueError): validate_action({'name':'create_desktop_folder','args':{'name':value}})
    def test_bad_app(self):
        for value in ['powershell','cmd','calc.exe',[]]:
            with self.assertRaises(ValueError): validate_action({'name':'open_app','args':{'app':value}})
    def test_no_shell(self): self.assertIsNone(parse_response('{"reply":"x","action":{"name":"shell","args":{"cmd":"whoami"}}}')[1])
    def test_no_embedded(self): self.assertIsNone(parse_response('text {"reply":"x","action":{"name":"system_status","args":{}}}')[1])
    def test_wrong_args(self):
        with self.assertRaises(ValueError): validate_action({'name':'system_status','args':{'extra':1}})
    def test_loopback(self):
        self.assertEqual(LocalAPI().base,'http://127.0.0.1:1234/v1')
        with self.assertRaises(ValueError): LocalAPI('http://example.com')
    def test_chat(self):
        a=LocalAPI()
        with patch.object(a,'request',return_value={'choices':[{'message':{'content':'{"reply":"ОК"}'}}]}) as call:
            self.assertEqual(a.chat('qwen','test'),'{"reply":"ОК"}')
            self.assertEqual(call.call_args.args[1]['model'],'qwen')
            self.assertEqual(call.call_args.args[0],'/chat/completions')
    def test_vision(self):
        a=LocalAPI()
        with patch.object(a,'request',return_value={'choices':[{'message':{'content':'ok'}}]}) as call:
            a.chat('qwen','test',image_url='data:image/jpeg;base64,abc')
            self.assertEqual(call.call_args.args[1]['messages'][-1]['content'][1]['type'],'image_url')

if __name__=='__main__': unittest.main()
