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


class V2Tests(unittest.TestCase):
    def test_window_requires_snapshot(self):
        import agent_core as c
        raw='{"reply":"click","action":{"name":"window_click","args":{"x":500,"y":100}}}'
        self.assertIsNone(c.parse_v2(raw)[1]); self.assertEqual(c.parse_v2(raw,True)[1]['args']['x'],500)
    def test_read_only_screen(self):
        import agent_core as c
        self.assertIsNone(c.parse_v2('{"reply":"x","action":{"name":"open_desktop","args":{}}}',True,False)[1])
    def test_invalid_coordinates(self):
        import agent_core as c
        for x in (-1,1001,True,1.5,'2'):
            with self.assertRaises(ValueError):c.validate_v2({'name':'window_click','args':{'x':x,'y':5}})
    def test_click_position(self):
        import agent_core as c
        self.assertEqual(c.click_position((10,20,110,220),1000,1000),(109,219))
        self.assertEqual(c.click_position((10,20,110,220),0,0),(10,20))
    def test_key_restrictions(self):
        import agent_core as c
        for key in ('win+r','ctrl+v','delete','alt+f4'):
            with self.assertRaises(ValueError):c.validate_v2({'name':'window_key','args':{'key':key}})
    def test_text_restrictions(self):
        import agent_core as c
        for txt in ('','a\nb','a'*501):
            with self.assertRaises(ValueError):c.validate_v2({'name':'window_type','args':{'text':txt}})
        self.assertEqual(c.validate_v2({'name':'window_type','args':{'text':'Привет'}})['args']['text'],'Привет')
    def test_no_second_model(self):
        import agent_core as c
        with patch.object(c,'loaded_models',return_value=[{'identifier':'other'}]),patch.object(c,'cli') as cmd:
            with self.assertRaises(RuntimeError):c.start_local_model('qwen/test')
            cmd.assert_not_called()
    def test_existing_model_reused(self):
        import agent_core as c
        with patch.object(c,'loaded_models',return_value=[{'identifier':'live','modelKey':'qwen/test'}]),patch.object(c.LocalAPI,'models',return_value=['live']),patch.object(c,'cli') as cmd:
            self.assertEqual(c.start_local_model('qwen/test'),'live');cmd.assert_not_called()
    def test_load_flags(self):
        import agent_core as c
        with patch.object(c,'loaded_models',return_value=[]),patch.object(c,'downloaded_models',return_value=[{'modelKey':'qwen/test'}]),patch.object(c.LocalAPI,'models',return_value=[]),patch.object(c,'cli') as cmd:
            self.assertEqual(c.start_local_model('qwen/test',8192,'0.45'),'skyagent-local');args=cmd.call_args.args;self.assertIn('--parallel',args);self.assertIn('0.45',args)
    def test_no_unlisted_model(self):
        import agent_core as c
        with patch.object(c,'loaded_models',return_value=[]),patch.object(c,'downloaded_models',return_value=[]),patch.object(c,'cli') as cmd:
            with self.assertRaises(RuntimeError):c.start_local_model('qwen/test')
            cmd.assert_not_called()
    def test_model_key(self):
        import agent_core as c
        for key in ('--all','x/../y','C:\\bad','x;calc','x y'):
            with self.assertRaises(ValueError):c.safe_model_key(key)
    def test_extended_prompt(self):
        import agent_core as c
        a=c.LocalAPI()
        with patch.object(a,'request',return_value={'choices':[{'message':{'content':'ok'}}]}) as call:
            self.assertEqual(c.chat_v2(a,'live','test',image='data:image/jpeg;base64,abc'),'ok')
            self.assertEqual(call.call_args.args[1]['messages'][-1]['content'][1]['type'],'image_url')

if __name__=="__main__": unittest.main()
