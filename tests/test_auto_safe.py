import unittest
import agent_core as core

class AutoSafeTests(unittest.TestCase):
    def test_allowed(self):
        for name,args in [('open_app',{'app':'notepad'}),('create_desktop_folder',{'name':'Test'}),('system_status',{}),('list_desktop',{}),('open_desktop',{})]:
            self.assertTrue(core.may_run_without_confirmation({'name':name,'args':args}))
    def test_window_and_invalid_denied(self):
        for name,args in [('window_click',{'x':.5,'y':.5}),('window_type',{'text':'test'}),('window_invoke',{'index':0}),('open_app',{'app':'powershell'}),('create_desktop_folder',{'name':'../test'}),('delete',{})]:
            self.assertFalse(core.may_run_without_confirmation({'name':name,'args':args}))
    def test_invalid_structure(self):
        self.assertFalse(core.may_run_without_confirmation(None))
        self.assertFalse(core.may_run_without_confirmation({'name':'system_status','args':{'extra':True}}))

if __name__=='__main__':unittest.main()
