import unittest
from unittest.mock import patch
import agent_core as core

class DirectCommandTests(unittest.TestCase):
    def test_open_browser(self):
        self.assertEqual(core.explicit_local_command('Открой браузер.'),{'name':'open_app','args':{'app':'browser'}})
        self.assertEqual(core.explicit_local_command('Пожалуйста, запусти Блокнот!')['args']['app'],'notepad')
    def test_no_spontaneous_or_compound(self):
        for text in ['Привет','Как дела?','Ты меня слышишь?','Не открывай браузер','Как открыть браузер?','Я сказал «открой браузер»','Открой браузер и сделай заказ','Открой браузер?','Открой браузер, а потом калькулятор']:
            self.assertIsNone(core.explicit_local_command(text),text)
    def test_folder(self):
        self.assertEqual(core.explicit_local_command('Создай на рабочем столе папку «My Docs»')['args']['name'],'My Docs')
        self.assertIsNone(core.explicit_local_command('Создай на рабочем столе папку «../test»'))
    def test_intent_gate(self):
        self.assertFalse(core.action_request('Что ты умеешь?'))
        self.assertFalse(core.action_request('Как открыть браузер?'))
        self.assertFalse(core.action_request('Не открывай браузер'))
        self.assertTrue(core.action_request('Открой браузер и найди информацию'))
    def test_browser_exec_not_protocol(self):
        with patch.object(core,'browser_executable',return_value=r'C:\Program Files\Browser\browser.exe'),patch.object(core.subprocess,'Popen') as popen:
            core.launch_browser()
            popen.assert_called_once_with([r'C:\Program Files\Browser\browser.exe','about:blank'],shell=False)
    def test_missing_browser(self):
        with patch.object(core,'browser_executable',side_effect=RuntimeError('missing')),patch.object(core.subprocess,'Popen') as popen:
            with self.assertRaises(RuntimeError):core.launch_browser()
            popen.assert_not_called()

if __name__=='__main__':unittest.main()
