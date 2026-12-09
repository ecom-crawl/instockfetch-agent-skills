import importlib.util
import pathlib
import subprocess
import unittest
from unittest.mock import patch, MagicMock
path=pathlib.Path('skills/target-data/scripts/instockfetch_api.py')
spec=importlib.util.spec_from_file_location('helper',path);helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
class SkillTests(unittest.TestCase):
    def test_invalid_inputs_do_not_send(self):
        for args in [['search','--q','lego','--limit','25'],['search'],['product','--tcin','../usage'],['stock','--tcin','123'],['stock','--tcin','123','--zip','5540'],['category','--category-id','x'],['stores','--zip','55403','--page','2']]:
            result=subprocess.run(['python3',str(path),*args],capture_output=True,text=True)
            self.assertEqual(result.returncode,2,args)
    def test_rejects_arbitrary_path(self):
        with self.assertRaises(ValueError):helper.get('//evil.example',key='test-only')
        with self.assertRaises(ValueError):helper.get('/v1/product/../usage',key='test-only')
    def test_request_parameters(self):
        opener=MagicMock();opener.open.return_value.__enter__.return_value.read.return_value=b'{}'
        with patch('urllib.request.build_opener',return_value=opener):helper.get('/v1/search',{'q':'a & b','zip':'55403','page':None},key='test-only',idempotency_key='stable')
        req=opener.open.call_args.args[0]
        self.assertIn('q=a+%26+b',req.full_url);self.assertNotIn('page',req.full_url);self.assertNotIn('test-only',req.full_url);self.assertEqual(req.get_header('Idempotency-key'),'stable')
if __name__=='__main__':unittest.main()
