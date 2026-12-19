import json
import threading
import unittest
import unified_agent as u

class UnifiedTests(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(u.parse('Привет'),('Привет',None))
    def test_inspect(self):
        raw=json.dumps({'reply':'Выбор','action':{'name':'inspect_window','args':{'hint':'Блокнот'}}})
        self.assertEqual(u.parse(raw)[1]['args']['hint'],'Блокнот')
        self.assertIsNone(u.parse(raw,False,False)[1])
    def test_inspect_invalid(self):
        for hint in ['', 'a\nb', 5, 'a'*101]:
            raw=json.dumps({'reply':'x','action':{'name':'inspect_window','args':{'hint':hint}}})
            self.assertIsNone(u.parse(raw)[1])
    def test_extra_fields(self):
        raw='{"reply":"x","action":{"name":"open_desktop","args":{}},"other":true}'
        self.assertIsNone(u.parse(raw)[1])
    def test_preview(self):
        self.assertEqual(u.preview('Привет'),'Привет')
        self.assertEqual(u.preview('<think>private'),'')
        self.assertEqual(u.preview('<think>private</think>{"reply":"Прив'),'Прив')
        self.assertEqual(u.preview('{"reply":"a\\nb","action":{}'),'a\nb')
        self.assertEqual(u.preview('{"action":{}'),'')
    def test_window_match(self):
        rows=[{'title':'Untitled - Notepad'},{'title':'Calculator'}]
        self.assertEqual(u.suggest(rows,'Блокнот'),0)
        self.assertIsNone(u.suggest(rows+rows,'Блокнот'))
        self.assertIsNone(u.suggest(rows,'unknown'))
    def test_sse(self):
        lines=[b'data: {"choices":[{"delta":{"reasoning_content":"private"}}]}\n',b'data: {"choices":[{"delta":{"content":"hello"}}]}\n',b'data: [DONE]\n']
        self.assertEqual(list(u.stream_parts(lines,threading.Event())),['hello'])
    def test_cancel(self):
        e=threading.Event();e.set()
        with self.assertRaises(RuntimeError):list(u.stream_parts([b'data: [DONE]\n'],e))
    def test_incomplete_stream(self):
        with self.assertRaises(RuntimeError):list(u.stream_parts([],threading.Event()))

if __name__=='__main__':unittest.main()
