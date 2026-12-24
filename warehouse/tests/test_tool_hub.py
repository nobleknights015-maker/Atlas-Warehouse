import hashlib, io, json, sys, tarfile, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tool_hub'))
import hub
class ToolHubTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'source.tar.gz'
        root='demo-'+'a'*40
        with tarfile.open(self.path,'w:gz') as t:
            for name,data in [('README.md',b'hello'),('docs/plan.md',b'plan'),('secret.txt',b'sensitive'),('docs/key.md',b'-----BEGIN PRIVATE KEY-----'),('../escape.md',b'escape'),('docs/dup.md',b'a'),('docs/dup.md',b'b')]:
                info=tarfile.TarInfo(root+'/'+name);info.size=len(data);t.addfile(info,io.BytesIO(data))
            link=tarfile.TarInfo(root+'/docs/link.md');link.type=tarfile.SYMTYPE;link.linkname='../../README.md';t.addfile(link)
        self.entry={'repo':'owner/demo','commit':'a'*40,'bytes':self.path.stat().st_size,'sha256':hashlib.sha256(self.path.read_bytes()).hexdigest()}
    def tearDown(self):self.tmp.cleanup()
    def test_registry_integrity(self):
        r=hub.load_registry();self.assertEqual(len(r['entries']),25);self.assertEqual(hub.resolve(r,'19')['repo'],'microsoft/markitdown')
        self.assertTrue(hub.query_registry(r,'document conversion'))
    def test_verified_read(self):
        self.assertEqual(hub.read_file(self.path,self.entry,'README.md')['text'],'hello')
        self.assertTrue(hub.verify(self.path,self.entry))
    def test_reject_tampered_archive(self):
        e=dict(self.entry,sha256='0'*64)
        with self.assertRaisesRegex(ValueError,'SHA-256'):hub.read_file(self.path,e,'README.md')
    def test_path_link_secret_and_duplicate_rejected(self):
        for name in ['../escape.md','/README.md','docs/link.md','secret.txt','docs/key.md','docs/dup.md']:
            with self.subTest(name=name), self.assertRaises(ValueError):hub.read_file(self.path,self.entry,name)
    def test_find_excludes_traversal_and_links(self):
        paths=[x['path'] for x in hub.find_files(self.path,self.entry,'.md',20)]
        self.assertIn('README.md',paths);self.assertNotIn('docs/link.md',paths);self.assertNotIn('../escape.md',paths)
    def test_bounded_limit(self):
        with self.assertRaises(ValueError):hub.find_files(self.path,self.entry,'',201)
if __name__=='__main__':unittest.main()
