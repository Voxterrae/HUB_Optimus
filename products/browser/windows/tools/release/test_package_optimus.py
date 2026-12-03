"""Real Git/CLI fixtures plus portable invalid-path checks; never execute fake PEs."""
import errno
import hashlib
import importlib.util
import contextlib
import copy
import io
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

SCRIPT = Path(__file__).with_name('package_optimus.py')
PUBLIC_HELP_INDEX = SCRIPT.with_name('fixtures')/'public_help_0_3_3.index.json'
PREFIX = 'Optimus_Browser_0.3.3_alpha/'
RUNTIME_FIXTURES = {
    'Search/Microsoft.AspNetCore.Authentication.BearerToken.dll': b'synthetic bearer runtime fixture\n',
    'Search/Microsoft.Extensions.Configuration.UserSecrets.dll': b'synthetic user secrets runtime fixture\n',
}


def write_utf8(path, text):
    # Fixed UTF-8/LF bytes on Python 3.9+; avoid locale encoding and CRLF translation.
    path.write_bytes(text.encode('utf-8'))


class PackagingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.src = self.root / 'source'
        self.bin = self.root / 'publish'
        self.search = self.root / 'search'
        self.search.mkdir()
        self.init_repository(self.search)
        self.track('src/Optimus.Search/Program.cs', '// search source\n', self.search)
        self.src.mkdir(); self.bin.mkdir()
        self.init_repository(self.src)
        self.track('Program.cs', '// synthetic source\n')
        self.track('bin/ignored.txt', 'build output')
        self.track('.env.example', 'API_KEY=\n')
        pe = bytearray(128); pe[:2] = b'MZ'
        struct.pack_into('<I', pe, 60, 64)
        pe[64:68] = b'PE\0\0'; struct.pack_into('<H', pe, 68, 0x8664)
        (self.bin/'Optimus.exe').write_bytes(pe)
        for name in ('Optimus.dll', 'Optimus.deps.json', 'Microsoft.Web.WebView2.Core.dll', 'PresentationFramework.dll', 'coreclr.dll', 'hostpolicy.dll', 'System.Private.CoreLib.dll'):
            (self.bin/name).write_bytes(b'synthetic managed assembly')
        write_utf8(self.bin/'Optimus.runtimeconfig.json', json.dumps({'runtimeOptions': {'tfm':'net10.0', 'includedFrameworks':[{'name':'Microsoft.NETCore.App','version':'10.0.14'}, {'name':'Microsoft.WindowsDesktop.App','version':'10.0.14'}]}}))
        host = self.bin/'Search'; host.mkdir()
        (host/'Optimus.SearchHost.exe').write_bytes(pe)
        # Real public-help importer output, independently observed in the native
        # Windows smoke. Synthetic PE/runtime bytes are never executed.
        self.catalog = json.loads(PUBLIC_HELP_INDEX.read_bytes())
        (host/'index.json').write_bytes(PUBLIC_HELP_INDEX.read_bytes())
        for name in ('Optimus.SearchHost.dll', 'Optimus.SearchHost.deps.json', 'Microsoft.AspNetCore.dll', 'Microsoft.AspNetCore.Server.Kestrel.Core.dll', 'coreclr.dll', 'hostpolicy.dll', 'System.Private.CoreLib.dll'):
            (host/name).write_bytes(b'synthetic runtime payload')
        write_utf8(host/'Optimus.SearchHost.runtimeconfig.json', json.dumps({'runtimeOptions': {'tfm':'net10.0', 'includedFrameworks':[{'name':'Microsoft.NETCore.App','version':'10.0.14'}, {'name':'Microsoft.AspNetCore.App','version':'10.0.14'}]}}))
        for name in ('GUIA_0_3_3.md', 'Search/README.md', 'Search/docs/PROTOCOL.md', 'Search/docs/VALIDATION.md', 'Search/docs/AI_GOVERNANCE_REVIEW.md'):
            target = self.bin/name; target.parent.mkdir(parents=True, exist_ok=True); write_utf8(target, 'Synthetic help fixture.')
        diagnostics = self.bin/'Diagnostics'; diagnostics.mkdir()
        (diagnostics/'Optimus.Windows.Smoke.exe').write_bytes(pe)
        for name in ('Optimus.Windows.Smoke.dll','Optimus.Windows.Smoke.deps.json','Optimus.Core.dll','coreclr.dll','hostpolicy.dll','System.Private.CoreLib.dll','PresentationFramework.dll','UIAutomationClient.dll','UIAutomationTypes.dll'):
            (diagnostics/name).write_bytes(b'synthetic diagnostic runtime')
        write_utf8(diagnostics/'Optimus.Windows.Smoke.runtimeconfig.json', json.dumps({'runtimeOptions': {'tfm':'net10.0-windows', 'includedFrameworks':[{'name':'Microsoft.NETCore.App','version':'10.0.14'}, {'name':'Microsoft.WindowsDesktop.App','version':'10.0.14'}]}}))
        write_utf8(self.bin/'Test-OptimusWindows.ps1', '# synthetic wrapper fixture only')
        write_utf8(self.bin/'GUIA_0_3_3.md', 'Synthetic current guide fixture: guía pública.\n')
        write_utf8(self.bin/'GUIA_0_3_2.md', 'Synthetic historical guide fixture; cannot replace the current guide.\n')
        notices = self.bin/'third-party'; notices.mkdir()
        for name in ('NETCore.LICENSE.txt', 'NETCore.THIRD-PARTY-NOTICES.txt', 'WindowsDesktop.LICENSE.txt', 'Microsoft-WebView2-LICENSE.txt', 'Microsoft-WebView2-NOTICE.txt', 'ASPNetCore.LICENSE.txt', 'ASPNetCore.THIRD-PARTY-NOTICES.txt'):
            write_utf8(notices/name, 'Synthetic notice fixture; not a vendor license.')
        self.meta = self.root/'meta.json'
        write_utf8(self.meta, json.dumps({'source_commit':'a'*40,'search_source_commit':'b'*40,'search_tests':'Synthetic host fixture only.','native_tests':'Synthetic test record; Windows not run.','companion_tests':'Synthetic fixture only.','companion_url':'https://example.com/companion','plugin_id':'synthetic-fixture','validation':'Windows execution pending.','decisions':'Private unsigned alpha.'}))
    def init_repository(self, source):
        subprocess.run(['git', 'init', '-q', str(source)], check=True)
        # Isolate line-ending conversion from user/global autocrlf/safecrlf settings.
        for option in ('core.autocrlf', 'core.safecrlf'):
            subprocess.run(['git', '-C', str(source), 'config', '--local', option, 'false'], check=True)
    def track(self, name, text, source=None):
        source = source or self.src
        path = source/name; path.parent.mkdir(parents=True, exist_ok=True)
        write_utf8(path, text)
        subprocess.run(['git','-C',str(source),'add','--',name], check=True)
    def run_cli(self, out='out'):
        return subprocess.run([sys.executable,str(SCRIPT),'--source-root',str(self.src),'--search-source-root',str(self.search),'--binary-root',str(self.bin),'--output-dir',str(self.root/out),'--metadata',str(self.meta)], capture_output=True, text=True)
    def symlink_or_skip(self, target, source):
        try:
            target.symlink_to(source)
        except NotImplementedError as exc:
            self.skipTest(f'Symlink creation unsupported: {exc}')
        except OSError as exc:
            # Windows requires Developer Mode or symlink privilege. Do not hide
            # unrelated creation failures or skip the other cases in the test.
            # Win32: INVALID_FUNCTION, NOT_SUPPORTED, PRIVILEGE_NOT_HELD.
            if (exc.errno in (errno.ENOSYS, errno.ENOTSUP)
                    or getattr(exc, 'winerror', None) in (1, 50, 1314)):
                self.skipTest(f'Symlink creation unavailable on this filesystem/account: {exc}')
            raise
    def test_requires_diagnostic_executable_wrapper_and_dependencies(self):
        # A structurally valid browser is incomplete if its promised diagnostic is missing.
        for name in ('Diagnostics/Optimus.Windows.Smoke.exe','Diagnostics/Optimus.Core.dll','Diagnostics/UIAutomationClient.dll','Test-OptimusWindows.ps1'):
            path = self.bin/name; original = path.read_bytes(); path.unlink()
            try:
                result = subprocess.run([sys.executable,str(SCRIPT),'--verify-publication',str(self.bin)],capture_output=True,text=True)
                self.assertNotEqual(result.returncode,0,name)
            finally: path.write_bytes(original)
    def test_rejects_wrong_diagnostic_architecture(self):
        path = self.bin/'Diagnostics/Optimus.Windows.Smoke.exe'; data = bytearray(path.read_bytes()); struct.pack_into('<H',data,68,0x14c);path.write_bytes(data)
        result = subprocess.run([sys.executable,str(SCRIPT),'--verify-publication',str(self.bin)],capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
    def test_rejects_framework_dependent_diagnostic(self):
        path = self.bin/'Diagnostics/Optimus.Windows.Smoke.runtimeconfig.json';write_utf8(path, json.dumps({'runtimeOptions':{'tfm':'net10.0-windows','framework':{'name':'Microsoft.WindowsDesktop.App','version':'10.0.14'}}}))
        result = subprocess.run([sys.executable,str(SCRIPT),'--verify-publication',str(self.bin)],capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
    def test_reproducible_package_and_complete_hashes(self):
        # Catches nondeterminism, untracked/build inclusion, and incomplete manifests.
        write_utf8(self.src/'untracked.txt', 'must not ship')
        result = self.run_cli(); self.assertEqual(result.returncode, 0, result.stderr)
        result = self.run_cli('out2'); self.assertEqual(result.returncode, 0, result.stderr)
        name = 'Optimus_Browser_Windows_0.3.3_alpha.zip'
        archive = self.root/'out'/name
        self.assertTrue(archive.is_file(), 'The release CLI must emit the 0.3.3 archive name')
        self.assertEqual(archive.read_bytes(), (self.root/'out2'/name).read_bytes())
        self.assertEqual((archive.with_suffix('.zip.sha256')).read_text(encoding='ascii').split()[0], hashlib.sha256(archive.read_bytes()).hexdigest())
        with zipfile.ZipFile(archive) as z:
            names = z.namelist()
            self.assertEqual(names, sorted(names))
            self.assertIn(PREFIX+'Source/Windows/Program.cs', names)
            self.assertIn(PREFIX+'Source/Search/src/Optimus.Search/Program.cs', names)
            self.assertIn(PREFIX+'Search/Optimus.SearchHost.exe', names)
            self.assertEqual(json.loads(z.read(PREFIX+'Search/index.json')), self.catalog)
            self.assertEqual(z.read(PREFIX+'GUIA_0_3_3.md').decode('utf-8'),
                             'Synthetic current guide fixture: guía pública.\n')
            self.assertIn(b'Commit servicio', z.read(PREFIX+'VALIDACION.md'))
            self.assertNotIn(PREFIX+'Source/Windows/bin/ignored.txt', names)
            self.assertNotIn(PREFIX+'Source/Windows/untracked.txt', names)
            manifest = z.read(PREFIX+'SHA256SUMS.txt').decode().splitlines()
            self.assertEqual(len(manifest), len(names)-1)
            for line in manifest:
                digest, path = line.split('  ', 1)
                self.assertEqual(hashlib.sha256(z.read(PREFIX+path)).hexdigest(), digest)
    def test_public_pilot_assets_ship_exactly_without_replacing_frozen_help(self):
        public = SCRIPT.parents[3]/'search'/'catalog'
        directory = self.bin/'Search'/'catalog'; directory.mkdir()
        expected = {}
        for name in ('public-pilot-v0.1.json', 'public-pilot-v0.1.provenance.json'):
            expected[name] = (public/name).read_bytes()
            (directory/name).write_bytes(expected[name])
        verified = subprocess.run([sys.executable, str(SCRIPT), '--verify-publication', str(self.bin)], capture_output=True, text=True)
        self.assertEqual(verified.returncode, 0, verified.stderr)
        built = self.run_cli(); self.assertEqual(built.returncode, 0, built.stderr)
        with zipfile.ZipFile(self.root/'out'/'Optimus_Browser_Windows_0.3.3_alpha.zip') as archive:
            manifest = archive.read(PREFIX+'SHA256SUMS.txt').decode('ascii')
            for name, data in expected.items():
                path = 'Search/catalog/'+name
                self.assertEqual(archive.read(PREFIX+path), data)
                self.assertIn(hashlib.sha256(data).hexdigest()+'  '+path+'\n', manifest)
            self.assertEqual(archive.read(PREFIX+'Search/index.json'), PUBLIC_HELP_INDEX.read_bytes())

    def test_rejects_missing_or_invalid_host_runtime_and_notices(self):
        # Catches a native-only ZIP, wrong-host architecture and stripped runtimes/notices.
        required = ('GUIA_0_3_3.md', 'Search/README.md', 'Search/docs/PROTOCOL.md', 'Search/Optimus.SearchHost.exe', 'Search/Optimus.SearchHost.dll',
                    'Search/Optimus.SearchHost.deps.json', 'Search/coreclr.dll',
                    'Search/Microsoft.AspNetCore.Server.Kestrel.Core.dll',
                    'coreclr.dll', 'PresentationFramework.dll',
                    'third-party/ASPNetCore.LICENSE.txt', 'third-party/ASPNetCore.THIRD-PARTY-NOTICES.txt',
                    'third-party/NETCore.THIRD-PARTY-NOTICES.txt', 'third-party/WindowsDesktop.LICENSE.txt',
                    'third-party/Microsoft-WebView2-NOTICE.txt')
        for name in required:
            with self.subTest(missing=name):
                target = self.bin/name; original = target.read_bytes(); target.unlink()
                try:
                    result = self.run_cli()
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertIn('Required publication file missing', result.stderr)
                finally:
                    target.write_bytes(original)
        target = self.bin/'Search/Optimus.SearchHost.exe'
        data = bytearray(target.read_bytes()); struct.pack_into('<H', data,68,0x14c)
        target.write_bytes(data)
        result = self.run_cli()
        self.assertEqual(result.returncode, 1)
        self.assertIn('AMD64', result.stderr)

    def test_verifies_publication_without_source_or_metadata(self):
        # Catches a build checker that cannot validate the actual publication independently.
        args = [sys.executable,str(SCRIPT),'--verify-publication',str(self.bin)]
        result = subprocess.run(args,capture_output=True,text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Verified publication', result.stdout)
        (self.bin/'Search/Optimus.SearchHost.exe').unlink()
        result = subprocess.run(args,capture_output=True,text=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('Required publication file missing', result.stderr)

    def runtime_fixture_packager(self):
        # Replace only pinned bytes for portable tests; all real validation runs.
        spec = importlib.util.spec_from_file_location('runtime_packager', SCRIPT)
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        fixture_hashes = {name.casefold(): hashlib.sha256(data).hexdigest()
                          for name, data in RUNTIME_FIXTURES.items()}
        patcher = patch.object(module, 'OFFICIAL_RUNTIME_FILES', fixture_hashes, create=True)
        patcher.start(); self.addCleanup(patcher.stop)
        return module

    def test_runtime_digest_pins_match_official_10_0_14_payloads(self):
        # Security pin data is independent of the synthetic bytes used below.
        spec = importlib.util.spec_from_file_location('pinned_packager', SCRIPT)
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        self.assertEqual(module.OFFICIAL_RUNTIME_FILES, {
            'search/microsoft.aspnetcore.authentication.bearertoken.dll':
                '8610b42bb97e9df002694aafe2364ecd21810bc2d0652cb0cbf267628d06ce7d',
            'search/microsoft.extensions.configuration.usersecrets.dll':
                '9b8e836f6fe0db69b4c5b7bbfab5445e886560099000e625078dfa9ac271f0f1',
        })

    def call_packager(self, module, mode='verify'):
        args = ['--verify-publication', str(self.bin)] if mode == 'verify' else [
            '--source-root', str(self.src), '--search-source-root', str(self.search),
            '--binary-root', str(self.bin), '--output-dir', str(self.root/'out'),
            '--metadata', str(self.meta)]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
            result = module.main(args)
        return result, errors.getvalue()

    def test_accepts_exact_runtime_paths_and_payloads_in_both_cli_modes(self):
        # Catches the actual runtime filename false positives and case-sensitive lookup.
        module = self.runtime_fixture_packager()
        for name, data in RUNTIME_FIXTURES.items():
            (self.bin/name).write_bytes(data)
        for mode in ('verify', 'package'):
            result, errors = self.call_packager(module, mode)
            self.assertEqual(result, 0, errors)
        with zipfile.ZipFile(self.root/'out'/'Optimus_Browser_Windows_0.3.3_alpha.zip') as archive:
            for name, data in RUNTIME_FIXTURES.items():
                self.assertEqual(archive.read(PREFIX+name), data)
        for name in RUNTIME_FIXTURES:
            # A temporary name also supports case-only renames on default NTFS.
            target = self.bin/name; intermediate = target.with_name('runtime-rename.tmp')
            target.rename(intermediate)
            intermediate.rename(self.bin/name.upper().replace('SEARCH/', 'Search/'))
        result, errors = self.call_packager(module)
        self.assertEqual(result, 0, errors)

    def test_rejects_runtime_wrong_bytes_and_same_basename_elsewhere(self):
        # Catches trusting only the path, only the hash, a basename or a substring.
        module = self.runtime_fixture_packager()
        for name, data in RUNTIME_FIXTURES.items():
            for wrong_name, wrong_data in ((name, data+b'changed'),
                    (Path(name).name, data), ('Search/nested/'+Path(name).name, data),
                    ('OtherSearch/'+Path(name).name, data), ('Source/'+name, data)):
                with self.subTest(name=wrong_name):
                    target = self.bin/wrong_name; target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(wrong_data)
                    try:
                        result, errors = self.call_packager(module)
                        self.assertEqual(result, 1, errors)
                    finally:
                        target.unlink()
                        while target.parent != self.bin and not any(target.parent.iterdir()):
                            target = target.parent; target.rmdir()

    def test_runtime_exception_does_not_apply_to_sources_or_private_files(self):
        # Catches reusing the publication exception in either source/privacy scan.
        module = self.runtime_fixture_packager()
        for source in (self.src, self.search):
            for name, data in RUNTIME_FIXTURES.items():
                with self.subTest(source=source, name=name):
                    self.track(name, data.decode(), source)
                    result, errors = self.call_packager(module, 'package')
                    self.assertEqual(result, 1, errors)
                    self.assertIn('Suspicious secret filename', errors)
                    subprocess.run(['git','-C',str(source),'rm','-q','-f','--',name], check=True)
        for name in ('Search/service.token', 'Search/.env', 'Search/profile/history.db'):
            with self.subTest(private=name):
                target = self.bin/name; target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(next(iter(RUNTIME_FIXTURES.values())))
                try:
                    result, errors = self.call_packager(module)
                    self.assertEqual(result, 1, errors)
                finally:
                    target.unlink()
                    if target.parent.name == 'profile': target.parent.rmdir()

    def test_runtime_exception_preserves_file_and_content_checks(self):
        # Catches bypassing symlink, empty/regular-file and content scans on exact paths.
        module = self.runtime_fixture_packager()
        name, data = next(iter(RUNTIME_FIXTURES.items()))
        target = self.bin/name
        for kind in ('symlink', 'directory', 'empty', 'credential'):
            with self.subTest(kind=kind):
                content = b'password='+b'A'*32 if kind == 'credential' else b''
                with patch.dict(module.OFFICIAL_RUNTIME_FILES, {name.casefold(): hashlib.sha256(content).hexdigest()}):
                    if kind == 'symlink':
                        outside = self.root/'runtime.dll'; outside.write_bytes(data)
                        self.symlink_or_skip(target, outside)
                    elif kind == 'directory': target.mkdir()
                    else: target.write_bytes(content)
                    try:
                        result, errors = self.call_packager(module)
                        self.assertEqual(result, 1, errors)
                        if kind == 'credential': self.assertIn('Potential credential content', errors)
                    finally:
                        if target.is_dir() and not target.is_symlink(): target.rmdir()
                        else: target.unlink()

    def test_rejects_missing_bundled_index_before_verifying_or_packaging(self):
        # Catches accepting a release whose default offline corpus was omitted.
        (self.bin/'Search/index.json').unlink()
        for mode in ('verify', 'package'):
            with self.subTest(mode=mode):
                result = self.run_cli() if mode == 'package' else subprocess.run([sys.executable,str(SCRIPT),'--verify-publication',str(self.bin)],capture_output=True,text=True)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn('Search/index.json', result.stderr)
                self.assertFalse((self.root/'out'/'Optimus_Browser_Windows_0.3.3_alpha.zip').exists())

    def test_rejects_changed_or_additional_records_in_frozen_public_help(self):
        # The distribution promises only its three public help documents, even
        # though the application's general-purpose importer accepts user catalogs.
        public = json.loads((SCRIPT.parents[3]/'search/catalog/optimus-help.json').read_text(encoding='utf-8'))
        note = {'url':'https://private.example/synthetic', 'title':'Synthetic local note',
                'content':'SYNTHETIC_PRIVATE_RECORD_FOR_TEST', 'source':'Synthetic personal catalog',
                'updatedUtc':'2026-10-30T00:00:00Z'}
        cases = {}
        extra = copy.deepcopy(public); extra['documents'].append(note)
        cases['extra record'] = extra
        replaced = copy.deepcopy(public); replaced['documents'][0] = note
        cases['replaced record'] = replaced
        changed = copy.deepcopy(public); changed['documents'][0]['content'] += ' SYNTHETIC_PRIVATE_RECORD_FOR_TEST'
        cases['changed public content'] = changed
        root_field = copy.deepcopy(public); root_field['personalNote'] = note['content']
        cases['additional root field'] = root_field
        document_field = copy.deepcopy(public); document_field['documents'][0]['personalNote'] = note['content']
        cases['additional document field'] = document_field
        for label, catalog in cases.items():
            for mode in ('verify', 'package'):
                with self.subTest(case=label, mode=mode):
                    write_utf8(self.bin/'Search/index.json', json.dumps(catalog, ensure_ascii=False))
                    result = self.run_cli() if mode == 'package' else subprocess.run([sys.executable,str(SCRIPT),'--verify-publication',str(self.bin)],capture_output=True,text=True)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertIn('Search/index.json', result.stderr)
                    self.assertNotIn(note['content'], result.stderr)
                    self.assertFalse((self.root/'out'/'Optimus_Browser_Windows_0.3.3_alpha.zip').exists())

    def test_accepts_public_help_cli_output_in_both_cli_modes(self):
        # Captured from the real CLI, not regenerated by a Python serializer.
        expected = PUBLIC_HELP_INDEX.read_bytes()
        self.assertEqual(hashlib.sha256(expected).hexdigest(),
                         '3f084892eae765fbd1d872beab3514def3967068e4103ebf9831a0d68b26b958')
        windows = expected.replace(b'\n', b'\r\n')
        # This exact digest was independently recorded by the native Windows
        # publication, which differs only in its 25 structural newlines.
        self.assertEqual(hashlib.sha256(windows).hexdigest(),
                         '18976d5bc476b8a8c2b7f653556f682e63ff00dc9f004453ce51a25f632a26b2')
        for line_ending, payload in (('LF', expected), ('CRLF', windows)):
            (self.bin/'Search/index.json').write_bytes(payload)
            for mode in ('verify', 'package'):
                with self.subTest(line_ending=line_ending, mode=mode):
                    result = self.run_cli() if mode == 'package' else subprocess.run([sys.executable,str(SCRIPT),'--verify-publication',str(self.bin)],capture_output=True,text=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
            with zipfile.ZipFile(self.root/'out'/'Optimus_Browser_Windows_0.3.3_alpha.zip') as archive:
                self.assertEqual(archive.read(PREFIX+'Search/index.json'), payload)

    def test_rejects_invalid_bundled_index_before_verifying_or_packaging(self):
        # Catches treating an existing corrupt, empty or out-of-contract corpus as valid.
        document = self.catalog['documents'][0]
        cases = {
            'malformed JSON': '{broken',
            'wrong root': '[]',
            'unsupported schema': json.dumps({'schemaVersion':2,'documents':[document]}),
            'missing documents': '{"schemaVersion":1}',
            'empty corpus': '{"schemaVersion":1,"documents":[]}',
            'invalid document': '{"schemaVersion":1,"documents":[null]}',
            'missing content': json.dumps({'schemaVersion':1,'documents':[{key:value for key,value in document.items() if key != 'content'}]}),
            'unsafe URL': json.dumps({'schemaVersion':1,'documents':[{**document,'url':'javascript:alert(1)'}]}),
            'long title': json.dumps({'schemaVersion':1,'documents':[{**document,'title':'a'*241}]}),
            'large content': json.dumps({'schemaVersion':1,'documents':[{**document,'content':'a'*(64*1024+1)}]}),
            'invalid UTC': json.dumps({'schemaVersion':1,'documents':[{**document,'updatedUtc':'not-a-date'}]}),
            'too many documents': json.dumps({'schemaVersion':1,'documents':[document]*1001}),
            'oversized file': json.dumps(self.catalog)+' '*(16*1024*1024),
        }
        for label, content in cases.items():
            for mode in ('verify', 'package'):
                with self.subTest(case=label, mode=mode):
                    write_utf8(self.bin/'Search/index.json', content)
                    result = self.run_cli() if mode == 'package' else subprocess.run([sys.executable,str(SCRIPT),'--verify-publication',str(self.bin)],capture_output=True,text=True)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertIn('Search/index.json', result.stderr)
                    self.assertNotIn('Traceback', result.stderr)
                    self.assertFalse((self.root/'out'/'Optimus_Browser_Windows_0.3.3_alpha.zip').exists())

    def test_rejects_host_framework_dependent_or_wrong_runtime_version(self):
        # Catches a host that requires an installed ASP.NET runtime or the wrong TFM.
        target = self.bin/'Search/Optimus.SearchHost.runtimeconfig.json'
        original = target.read_bytes()
        for config in ({'runtimeOptions':{'tfm':'net10.0','framework':{'name':'Microsoft.AspNetCore.App','version':'10.0.14'}}},
                       {'runtimeOptions':{'tfm':'net8.0','includedFrameworks':[{'name':'Microsoft.NETCore.App','version':'8.0.0'}, {'name':'Microsoft.AspNetCore.App','version':'8.0.0'}]}},
                       {'runtimeOptions':{'tfm':'net10.0','includedFrameworks':[{'name':'Microsoft.NETCore.App','version':'10.0.14'}]}},
                       {'runtimeOptions':{'tfm':'net10.0','includedFrameworks':[{'name':'Microsoft.NETCore.App','version':'10.0.14'}, {'name':'Microsoft.AspNetCore.App','version':'10.0.15'}]}}):
            with self.subTest(config=config):
                write_utf8(target, json.dumps(config))
                result = self.run_cli()
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn('runtimeconfig', result.stderr)
        target.write_bytes(original)

    def test_rejects_private_search_sources_and_qa_publication(self):
        # Catches omissions of the second source privacy scan and QA/runtime spill.
        for name, text in [('service.token', 'A'*64), ('profile/history.db','private'), ('Config.cs','// key '+'sk-proj-'+'A'*48)]:
            with self.subTest(source=name):
                self.track(name, text, self.search)
                self.assertEqual(self.run_cli().returncode, 1)
                subprocess.run(['git','-C',str(self.search),'rm','-q','-f','--',name],check=True)
        for name in ('QA/trace.txt', 'Search/artifacts/test.log', 'Search/service.token', 'Search/profiles/data.txt'):
            with self.subTest(binary=name):
                target = self.bin/name; target.parent.mkdir(parents=True,exist_ok=True); write_utf8(target, 'private runtime output')
                self.assertEqual(self.run_cli().returncode, 1)
                target.unlink()
                while target.parent != self.bin and not any(target.parent.iterdir()):
                    target = target.parent; target.rmdir()

    def test_requires_search_source_root_and_search_provenance(self):
        # Catches silently packaging no host source or publishing undocumented provenance.
        args = [sys.executable,str(SCRIPT),'--source-root',str(self.src),'--binary-root',str(self.bin),'--output-dir',str(self.root/'out'),'--metadata',str(self.meta)]
        result = subprocess.run(args,capture_output=True,text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('--search-source-root', result.stderr)
        meta = json.loads(self.meta.read_text(encoding='utf-8')); del meta['search_source_commit']; write_utf8(self.meta, json.dumps(meta))
        result = self.run_cli()
        self.assertEqual(result.returncode, 1)
        self.assertIn('search_source_commit', result.stderr)

    def test_rejects_wrong_machine_missing_runtime_or_empty_payload(self):
        # Catches shipping an incompatible apphost, framework-dependent build, or truncation.
        for case in ('machine','runtime','empty','missing'):
            with self.subTest(case=case):
                target = self.bin/'Optimus.exe'; original = target.read_bytes()
                config = self.bin/'Optimus.runtimeconfig.json'; oldconfig = config.read_bytes()
                if case == 'machine':
                    data = bytearray(original); struct.pack_into('<H', data,68,0x14c); target.write_bytes(data)
                if case == 'runtime': write_utf8(config, '{"runtimeOptions":{"framework":{"name":"Microsoft.NETCore.App"}}}')
                if case == 'empty': target.write_bytes(b'')
                if case == 'missing': target.unlink()
                self.assertNotEqual(self.run_cli().returncode,0)
                target.write_bytes(original); config.write_bytes(oldconfig)
    def test_rejects_sensitive_source_binary_symlink_and_unsafe_path(self):
        # Catches secret inclusion and escaping the declared roots.
        for name, content in [('credentials.json','{}'),('.env','KEY=value'),('Config.cs','// token: '+'sk-proj-'+'A'*48)]:
            with self.subTest(name=name):
                self.track(name,content)
                self.assertNotEqual(self.run_cli().returncode,0)
                subprocess.run(['git','-C',str(self.src),'rm','-q','-f','--',name],check=True)
        (self.bin/'userdata').mkdir(); write_utf8(self.bin/'userdata'/'history.db', 'private')
        self.assertNotEqual(self.run_cli().returncode,0)
        (self.bin/'userdata'/'history.db').unlink(); (self.bin/'userdata').rmdir()
        with self.subTest(kind='symlink'):
            self.symlink_or_skip(self.bin/'linked.dll', self.meta)
            self.assertNotEqual(self.run_cli().returncode,0)
    def test_rejects_windows_unsafe_names_and_case_collisions(self):
        spec = importlib.util.spec_from_file_location('path_packager', SCRIPT)
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        for name in ('CON.txt', 'bad?.txt'):
            with self.subTest(name=name):
                with self.assertRaisesRegex(module.PackagingError, 'Unsafe archive path'):
                    module.safe_path(name)
        # Default NTFS cannot represent these invalid states. Keep real CLI/FS
        # coverage on Linux; lexical and ZIP tests still exercise the guards on Windows.
        if sys.platform != 'win32':
            for name in ('CON.txt', 'bad?.txt', 'optimus.DLL'):
                with self.subTest(filesystem_name=name):
                    target = self.bin/name
                    write_utf8(target, 'invalid Windows publication entry')
                    try:
                        self.assertNotEqual(self.run_cli().returncode, 0)
                    finally:
                        target.unlink()
        # Inject only the impossible directory listing/alias read, on every OS.
        # Real publication validation must still reject both case-folded entries.
        paths = list(self.bin.rglob('*')) + [self.bin/'optimus.DLL']
        read_file = module.read_file
        def read_alias(base, name):
            return read_file(base, 'Optimus.dll' if name == 'optimus.DLL' else name)
        with patch.object(Path, 'rglob', return_value=paths), patch.object(module, 'read_file', side_effect=read_alias):
            with self.assertRaisesRegex(module.PackagingError, 'Case-insensitive publication path collision'):
                module.collect_binary(self.bin)
    def test_zip_verifier_rejects_tampering_and_traversal(self):
        spec = importlib.util.spec_from_file_location('packager', SCRIPT)
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        archive = self.root/'bad.zip'
        cases = (
            ('tampering', {PREFIX+'a.txt':b'tampered', PREFIX+'SHA256SUMS.txt':('0'*64+'  a.txt\n').encode()}, 'Manifest mismatch'),
            ('traversal', {PREFIX+'../escape.txt':b'bad', PREFIX+'SHA256SUMS.txt':b''}, 'Unsafe archive path'),
            ('reserved Windows name', {PREFIX+'CON.txt':b'bad', PREFIX+'SHA256SUMS.txt':b''}, 'Unsafe archive path'),
            ('invalid Windows character', {PREFIX+'bad?.txt':b'bad', PREFIX+'SHA256SUMS.txt':b''}, 'Unsafe archive path'),
            ('case collision', {PREFIX+'Optimus.dll':b'one', PREFIX+'optimus.DLL':b'two', PREFIX+'SHA256SUMS.txt':b''}, 'Archive ordering or duplicate paths invalid'),
        )
        for label, entries, error in cases:
            with self.subTest(case=label):
                # ZIP member names can represent invalid Windows paths on all hosts.
                with zipfile.ZipFile(archive,'w') as z:
                    for name in sorted(entries): z.writestr(name,entries[name])
                with self.assertRaisesRegex(module.PackagingError, error): module.verify_zip(archive)
    def test_refuses_reserved_binary_document_collision(self):
        write_utf8(self.bin/'LEEME.txt', 'misleading readme')
        self.assertNotEqual(self.run_cli().returncode,0)


    def net11_fixture(self):
        """Only synthetic payload pins change; actual path/content/runtime checks run."""
        spec = importlib.util.spec_from_file_location('net11_packager', SCRIPT)
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        runtime_bytes = {name: data + b'net11 fixture\n' for name, data in RUNTIME_FIXTURES.items()}
        hashes = {name.casefold(): hashlib.sha256(data).hexdigest() for name, data in runtime_bytes.items()}
        patcher = patch.object(module, 'NET11_RUNTIME_FILES', hashes, create=True)
        patcher.start(); self.addCleanup(patcher.stop)
        for name, data in runtime_bytes.items():
            (self.bin/name).write_bytes(data)
        for name in ('Optimus.runtimeconfig.json', 'Search/Optimus.SearchHost.runtimeconfig.json',
                     'Diagnostics/Optimus.Windows.Smoke.runtimeconfig.json'):
            config = json.loads((self.bin/name).read_bytes())
            options = config['runtimeOptions']
            options['tfm'] = options['tfm'].replace('net10.0', 'net11.0')
            for framework in options['includedFrameworks']:
                framework['version'] = '11.0.0'
            write_utf8(self.bin/name, json.dumps(config))
        notice_bytes = {name: b'Synthetic .NET 11 notice fixture; no vendor license.\n' for name in (
            'NETCore.LICENSE.txt', 'NETCore.THIRD-PARTY-NOTICES.txt', 'WindowsDesktop.LICENSE.txt',
            'ASPNetCore.LICENSE.txt', 'ASPNetCore.THIRD-PARTY-NOTICES.txt')}
        notice_hashes = {'third-party/'+name: hashlib.sha256(data).hexdigest() for name, data in notice_bytes.items()}
        patcher = patch.object(module, 'NET11_NOTICE_FILES', notice_hashes, create=True)
        patcher.start(); self.addCleanup(patcher.stop)
        for name, data in notice_bytes.items():
            (self.bin/'third-party'/name).write_bytes(data)
        return module, runtime_bytes

    def call_profile_packager(self, module, profile='net11', mode='verify'):
        args = ['--verify-publication', str(self.bin)] if mode == 'verify' else [
            '--source-root', str(self.src), '--search-source-root', str(self.search),
            '--binary-root', str(self.bin), '--output-dir', str(self.root/'out'),
            '--metadata', str(self.meta)]
        if profile is not None:
            args += ['--runtime-profile', profile]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
            result = module.main(args)
        return result, errors.getvalue()

    def test_net11_requires_explicit_profile_and_accepts_both_cli_modes(self):
        module, _ = self.net11_fixture()
        (self.root/'out').mkdir()
        prior=self.root/'out'/'Optimus_Browser_Windows_0.3.3_alpha.zip'
        prior.write_bytes(b'previous .NET10 package sentinel')
        for mode in ('verify', 'package'):
            result, error = self.call_profile_packager(module, None, mode)
            self.assertEqual(result, 1, error)
            result, error = self.call_profile_packager(module, 'net11', mode)
            self.assertEqual(result, 0, error)
        artifact=self.root/'out'/'Optimus_Browser_Windows_0.3.3_alpha_net11.zip'
        self.assertTrue(artifact.exists())
        self.assertEqual(prior.read_bytes(),b'previous .NET10 package sentinel')
        with zipfile.ZipFile(artifact) as archive:
            validation=archive.read(PREFIX+'VALIDACION.md').decode('utf-8')
            self.assertIn('net11',validation)
            self.assertIn('11.0.0',validation)

    def test_net11_rejects_mixed_framework_versions_shapes_and_tfms(self):
        module, _ = self.net11_fixture()
        for name in ('Optimus.runtimeconfig.json', 'Search/Optimus.SearchHost.runtimeconfig.json',
                     'Diagnostics/Optimus.Windows.Smoke.runtimeconfig.json'):
            target = self.bin/name; original = target.read_bytes()
            config = json.loads(original)
            variants = []
            for version in ('10.0.14', '11.0.1'):
                item = copy.deepcopy(config); item['runtimeOptions']['includedFrameworks'][0]['version'] = version
                variants.append(item)
            for tfm in ('net10.0', 'net11.0-invalid', 'net12.0'):
                item = copy.deepcopy(config); item['runtimeOptions']['tfm'] = tfm; variants.append(item)
            for addition in ({'name':'Microsoft.NETCore.App','version':'11.0.0'},
                             {'name':'Unknown.Framework','version':'11.0.0'}):
                item = copy.deepcopy(config); item['runtimeOptions']['includedFrameworks'].append(addition); variants.append(item)
            item = copy.deepcopy(config); item['runtimeOptions']['framework'] = {'name':'Microsoft.NETCore.App','version':'11.0.0'}; variants.append(item)
            item = copy.deepcopy(config); item['runtimeOptions']['frameworks'] = []; variants.append(item)
            item = copy.deepcopy(config); item['runtimeOptions']['includedFrameworks'][0]['name'] = []; variants.append(item)
            for index, variant in enumerate(variants):
                with self.subTest(component=name, variant=index):
                    write_utf8(target,json.dumps(variant))
                    try:
                        result,error = self.call_profile_packager(module)
                        self.assertEqual(result,1,error)
                        self.assertIn('runtimeconfig',error)
                    finally:target.write_bytes(original)

    def test_default_profile_rejects_mixed_net10_patches(self):
        target = self.bin/'Optimus.runtimeconfig.json'
        config = json.loads(target.read_bytes())
        config['runtimeOptions']['includedFrameworks'][0]['version'] = '10.0.15'
        write_utf8(target,json.dumps(config))
        result = self.run_cli()
        self.assertEqual(result.returncode,1,result.stderr)
        self.assertIn('runtimeconfig',result.stderr)

    def test_net11_search_runtime_tfm_is_portable_in_both_cli_modes(self):
        module, _ = self.net11_fixture()
        target = self.bin/'Search/Optimus.SearchHost.runtimeconfig.json'
        original = target.read_bytes()
        for tfm in ('net11.0-windows', 'net11.0-windows98765.4321'):
            config = json.loads(original)
            config['runtimeOptions']['tfm'] = tfm
            write_utf8(target, json.dumps(config))
            for mode in ('verify', 'package'):
                with self.subTest(tfm=tfm, mode=mode):
                    result, error = self.call_profile_packager(module, mode=mode)
                    self.assertEqual(result, 1, error)
                    self.assertIn('runtimeconfig', error)

    def test_net11_windows_runtime_tfm_rejects_unreviewed_platform_versions(self):
        module, _ = self.net11_fixture()
        for name in ('Optimus.runtimeconfig.json', 'Diagnostics/Optimus.Windows.Smoke.runtimeconfig.json'):
            target = self.bin/name
            original = target.read_bytes()
            config = json.loads(original)
            config['runtimeOptions']['tfm'] = 'net11.0-windows98765.4321'
            write_utf8(target, json.dumps(config))
            try:
                result, error = self.call_profile_packager(module)
                self.assertEqual(result, 1, error)
                self.assertIn('runtimeconfig', error)
            finally:
                target.write_bytes(original)

    def test_profile_exception_is_never_union_of_runtime_versions(self):
        module, runtime_bytes = self.net11_fixture()
        old_hashes = {name.casefold(): hashlib.sha256(data).hexdigest() for name,data in RUNTIME_FIXTURES.items()}
        with patch.object(module,'OFFICIAL_RUNTIME_FILES',old_hashes):
            for name,data in RUNTIME_FIXTURES.items():
                target=self.bin/name;target.write_bytes(data)
                try:
                    result,error=self.call_profile_packager(module)
                    self.assertEqual(result,1,error)
                    self.assertIn('Suspicious secret filename',error)
                finally:target.write_bytes(runtime_bytes[name])

    def test_net11_runtime_exception_keeps_privacy_and_scope_checks(self):
        module,runtime_bytes=self.net11_fixture()
        for name,data in runtime_bytes.items():
            for wrong_name in (Path(name).name,'Search/nested/'+Path(name).name,'profiles/'+Path(name).name):
                target=self.bin/wrong_name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
                try:
                    result,error=self.call_profile_packager(module)
                    self.assertEqual(result,1,error)
                finally:
                    target.unlink()
                    while target.parent != self.bin and not any(target.parent.iterdir()):
                        target=target.parent;target.rmdir()
            target=self.bin/name;target.write_bytes(data+b'changed')
            result,error=self.call_profile_packager(module);self.assertEqual(result,1,error);target.write_bytes(data)
        for source in (self.src,self.search):
            name=next(iter(runtime_bytes));self.track(name,runtime_bytes[name].decode(),source)
            try:
                result,error=self.call_profile_packager(module,mode='package')
                self.assertEqual(result,1,error)
                self.assertIn('Suspicious secret filename',error)
            finally:
                subprocess.run(['git','-C',str(source),'rm','--cached','--',name],check=True,capture_output=True)
                (source/name).unlink()
        # Even a pinned digest does not bypass content inspection.
        name=next(iter(runtime_bytes));data=b'password='+b'x'*24
        (self.bin/name).write_bytes(data)
        with patch.dict(module.NET11_RUNTIME_FILES,{name.casefold():hashlib.sha256(data).hexdigest()}):
            result,error=self.call_profile_packager(module)
            self.assertEqual(result,1,error);self.assertIn('Potential credential content',error)

    def test_net11_notices_require_exact_reviewed_bytes(self):
        module,_=self.net11_fixture()
        for name in module.NET11_NOTICE_FILES:
            target=self.bin/name;original=target.read_bytes();target.write_bytes(b'old runtime notice')
            try:
                result,error=self.call_profile_packager(module)
                self.assertEqual(result,1,error);self.assertIn('notice',error)
            finally:target.write_bytes(original)

    def test_net11_production_pins_match_verified_runtime_and_notice_bytes(self):
        spec=importlib.util.spec_from_file_location('net11_production_pins',SCRIPT)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        self.assertEqual(module.NET11_RUNTIME_FILES,{
            'search/microsoft.aspnetcore.authentication.bearertoken.dll':'73e26d6e47a415ae87c087e2d2aaa188535bb215d972b3d619d7b285082c88a0',
            'search/microsoft.extensions.configuration.usersecrets.dll':'58a03642197353d21f5c120790c7a0d9b5bf5c7f9dd4e0d4d58f83b6095d8aef',
        })
        notices=SCRIPT.parents[2]/'docs/third-party/net11'
        for name,digest in module.NET11_NOTICE_FILES.items():
            notice=notices/Path(name).name
            self.assertEqual(hashlib.sha256(notice.read_bytes()).hexdigest(),digest)
            # Git checkout must retain the official bytes, including CRLF notices.
            raw=subprocess.check_output(['git','hash-object','--no-filters',str(notice)],text=True).strip()
            filtered=subprocess.check_output(['git','hash-object','--path='+str(notice),str(notice)],text=True).strip()
            self.assertEqual(raw,filtered)

    def test_exact_brave_gateway_omissions_in_both_archives(self):
        # Use the actual tracked inventory as an independent oracle for this candidate.
        search_root = SCRIPT.parents[3]/'search'
        paths = subprocess.check_output(
            ['git', '-C', str(search_root), 'ls-files', 'providers/brave/gateway'],
            text=True).splitlines()
        self.assertEqual(len(paths), 9)
        for name in paths:
            self.track(name, '// reviewed companion fixture', self.search)
        for profile in ('net10', 'net11'):
            with self.subTest(profile=profile):
                if profile == 'net10':
                    run = self.run_cli()
                    self.assertEqual(run.returncode, 0, run.stderr)
                    archive_name = 'Optimus_Browser_Windows_0.3.3_alpha.zip'
                else:
                    module, _ = self.net11_fixture()
                    result, error = self.call_profile_packager(module, mode='package')
                    self.assertEqual(result, 0, error)
                    archive_name = module.NET11_ARCHIVE
                with zipfile.ZipFile(self.root/'out'/archive_name) as archive:
                    names = archive.namelist()
                    self.assertFalse(any('/providers/brave/gateway/' in name for name in names))
                    validation = archive.read(PREFIX+'VALIDACION.md').decode()
                    report = validation.split('## Fuentes omitidas de Source/Search (9)\n\n')[1]
                    self.assertEqual(report.split('\n\n', 1)[0].splitlines(),
                                     [f'- `{path}`' for path in sorted(paths)])
                    self.assertIn(PREFIX+'Source/Search/src/Optimus.Search/Program.cs', names)

    def test_gateway_inventory_rejects_partial_unreviewed_and_wrong_scope(self):
        first = 'providers/brave/gateway/PROTOCOL.md'
        self.track(first, 'synthetic protocol', self.search)
        partial = self.run_cli()
        self.assertEqual(partial.returncode, 1)
        self.assertIn('Incomplete Brave gateway source inventory', partial.stderr)
        self.track('providers/brave/gateway/bin/extra.cs', 'unexpected', self.search)
        extra = self.run_cli()
        self.assertEqual(extra.returncode, 1)
        self.assertIn('Gateway source directory refused', extra.stderr)
        self.track(first, 'wrong scope', self.src)
        wrong_scope = self.run_cli()
        self.assertEqual(wrong_scope.returncode, 1)
        self.assertIn('Gateway source directory refused', wrong_scope.stderr)
        self.assertFalse((self.root/'out').exists())

    def test_net11_gateway_source_guard_stays_closed(self):
        module,_=self.net11_fixture()
        self.track('providers/brave/gateway/Program.cs','// separate gateway\n',self.search)
        result,error=self.call_profile_packager(module,mode='package')
        self.assertEqual(result,1,error);self.assertIn('Gateway source directory refused',error)

    def test_unknown_runtime_profile_is_rejected(self):
        result=subprocess.run([sys.executable,str(SCRIPT),'--verify-publication',str(self.bin),
                               '--runtime-profile','net12'],capture_output=True,text=True)
        self.assertEqual(result.returncode,2,result.stderr)

if __name__ == '__main__': unittest.main()
