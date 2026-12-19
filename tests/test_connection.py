import unittest
from unittest.mock import Mock,patch
import urllib.error
import agent_core as c

class ConnectionTests(unittest.TestCase):
    def api(self,models,ids):
        api=Mock()
        api.models.return_value=ids
        api.request.return_value={'models':models}
        return api
    def row(self,key,kind,ids):
        return {'key':key,'type':kind,'loaded_instances':[{'id':i} for i in ids]}
    def test_catalog_is_not_loaded(self):
        api=self.api([self.row('qwen','llm',['live']),self.row('other','llm',[])],['live','other'])
        self.assertEqual(c.connection_state(api)[1],['live'])
    def test_embedding_not_chat(self):
        api=self.api([self.row('qwen','llm',['live']),self.row('embed','embedding',['emb'])],['live','emb'])
        self.assertEqual(c.connection_state(api)[1],['live'])
    def test_multiple_loaded(self):
        api=self.api([self.row('qwen','llm',['one','two'])],['one','two'])
        self.assertEqual(c.connection_state(api)[1],[])
    def test_no_guess(self):
        api=self.api([self.row('qwen','llm',['live'])],['qwen'])
        self.assertEqual(c.connection_state(api)[1],[])
    def test_empty(self):
        api=self.api([self.row('qwen','llm',[])],['qwen'])
        self.assertEqual(c.connection_state(api)[1],[])
    def test_old_cli(self):
        api=self.api([],['live','downloaded'])
        with patch.object(c,'native_loaded_models',return_value=None),patch.object(c,'loaded_models',return_value=[{'identifier':'live','type':'llm'}]):
            self.assertEqual(c.connection_state(api)[1],['live'])
    def test_bad_schema(self):
        api=self.api([{'key':'qwen'}],['qwen'])
        with self.assertRaises(RuntimeError):c.connection_state(api)
    def test_native_url(self):
        api=c.LocalAPI()
        with patch.object(api.opener,'open') as op:
            op.return_value.__enter__.return_value.read.return_value=b'{"models":[]}'
            c.native_loaded_models(api)
            self.assertEqual(op.call_args.args[0].full_url,'http://127.0.0.1:1234/api/v1/models')

if __name__=='__main__':unittest.main()
