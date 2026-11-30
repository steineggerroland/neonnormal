import importlib.util
from pathlib import Path
import stat
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('deploy', Path(__file__).parents[1] / 'scripts/deploy.py')
deploy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deploy)

class FakeSFTP:
    def __init__(self, fail=False):
        self.files = {'/site/index.html': b'old', '/site/unrelated.txt': b'keep'}
        self.dirs = {'/', '/site'}
        self.fail = fail
        self.published = []
    def lstat(self, p):
        if p not in self.dirs: raise FileNotFoundError(p)
        return SimpleNamespace(st_mode=stat.S_IFDIR)
    def mkdir(self, p): self.dirs.add(p)
    def put(self, source, dest, confirm): self.files[dest] = Path(source).read_bytes()
    def posix_rename(self, source, dest):
        if self.fail: raise OSError('rename unsupported')
        self.files[dest] = self.files.pop(source)
        self.published.append(dest)
    def remove(self, p):
        if p not in self.files: raise FileNotFoundError(p)
        del self.files[p]

class ParamikoCompatibilityTests(unittest.TestCase):
    def test_known_hosts_and_reject_policy_with_installed_paramiko(self):
        import paramiko
        # Exercise the real library used by deployment, without a network connection.
        key = paramiko.RSAKey.generate(2048)
        with tempfile.TemporaryDirectory() as t:
            hosts = Path(t) / 'known_hosts'
            hosts.write_text(f'example.invalid {key.get_name()} {key.get_base64()}\n')
            with paramiko.SSHClient() as client:
                client.load_host_keys(str(hosts))
                self.assertTrue(client.get_host_keys().check('example.invalid', key))
                policy = paramiko.RejectPolicy()
                client.set_missing_host_key_policy(policy)
                # Logging normally uses the transport; this test is deliberately offline.
                with patch.object(client, '_log'), self.assertRaises(paramiko.SSHException):
                    policy.missing_host_key(client, 'unknown.invalid', key)


class DeployTests(unittest.TestCase):
    def test_reject_unsafe_targets(self):
        for p in ['', 'relative', '/site/../other', '/site\nother']:
            with self.subTest(p=p), self.assertRaises(ValueError): deploy.remote_root(p)
    def test_assets_before_pages_and_no_unrelated_deletion(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / 'index.html').write_text('new')
            (root / 'style.css').write_text('css')
            server = FakeSFTP()
            deploy.upload(server, root, '/site')
            self.assertEqual(server.published, ['/site/style.css', '/site/index.html'])
            self.assertEqual(server.files['/site/unrelated.txt'], b'keep')
    def test_upload_to_confined_account_root(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / 'index.html').write_text('new')
            (root / 'assets').mkdir()
            (root / 'assets/style.css').write_text('css')
            server = FakeSFTP()
            deploy.upload(server, root, '/')
            self.assertEqual(server.published, ['/assets/style.css', '/index.html'])
            self.assertEqual(server.files['/index.html'], b'new')
            self.assertEqual(server.files['/site/unrelated.txt'], b'keep')
    def test_failed_rename_keeps_previous_page_and_removes_temp(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t); (root / 'index.html').write_text('new')
            server = FakeSFTP(fail=True)
            with self.assertRaises(OSError): deploy.upload(server, root, '/site')
            self.assertEqual(server.files, {'/site/index.html': b'old', '/site/unrelated.txt': b'keep'})
    def test_reject_symlink(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t); (root / 'index.html').write_text('page')
            (root / 'leak').symlink_to('/etc/hosts')
            with self.assertRaises(ValueError): deploy.build_files(root)

if __name__ == '__main__': unittest.main()
