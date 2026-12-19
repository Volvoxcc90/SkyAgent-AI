import unittest
from unittest.mock import patch
import agent_core as c
import agent_final as f

class FinalTests(unittest.TestCase):
    def test_invoke_is_bounded(self):
        for value in (-1,60,True,'0'):
            with self.assertRaises(ValueError):
                c.validate_v2({'name':'window_invoke','args':{'index':value}})
        self.assertEqual(c.validate_v2({'name':'window_invoke','args':{'index':0}})['args']['index'],0)
    def test_invoke_requires_screen(self):
        raw='{"reply":"x","action":{"name":"window_invoke","args":{"index":0}}}'
        self.assertIsNone(c.parse_v2(raw)[1])
        self.assertIsNone(c.parse_v2(raw,True,False)[1])
        self.assertIsNotNone(c.parse_v2(raw,True)[1])
    def test_control_identity(self):
        row={'rid':'1,2,3','name':'OK','kind':'ControlType.Button'}
        target={'hwnd':123,'pid':456,'title':'Test','uia':[row]}
        self.assertIn('OK',c.describe_v2({'name':'window_invoke','args':{'index':0}},target))
        with patch.object(f,'fixed_ps',return_value={'invoked':True}) as run:
            self.assertIn('вызван',f.invoke_control(target,0))
            self.assertEqual(run.call_args.args[1],{'hwnd':123,'pid':456,'invoke':True,**row})
        with self.assertRaises(ValueError):f.control_at(target,1)
    def test_voice_is_text_only(self):
        with patch.object(f,'fixed_ps',return_value={'text':'Привет','confidence':.9}):
            self.assertEqual(f.offline_dictation(),'Привет')
        with patch.object(f,'fixed_ps',return_value={'text':1}):
            with self.assertRaises(RuntimeError):f.offline_dictation()
    def test_invoke_unconfirmed(self):
        with patch.object(f,'fixed_ps',return_value={}):
            with self.assertRaises(RuntimeError):f.invoke_control({'hwnd':1,'pid':2,'uia':[{'rid':'1','name':'OK','kind':'ControlType.Button'}]},0)

if __name__=='__main__':unittest.main()
