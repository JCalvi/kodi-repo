"""Offline tests of binary repository routing; never downloads or publishes."""
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
import build_repository as repo

ADDON = 'pvr.mediaportal.standalone'
ENTRY = {'id': ADDON, 'repository': 'JCalvi/' + ADDON, 'kodi_versions': ['21', '22']}

def package(api, addon=ADDON, revision=None):
    data = io.BytesIO()
    with ZipFile(data, 'w') as z:
        z.writestr(addon + '/addon.xml', f'<addon id="{addon}" version="1.0.0"><requires><import addon="kodi.binary.instance.pvr" version="{api}"/></requires><extension point="kodi.pvrclient" library_windows="{addon}.dll"/><extension point="xbmc.addon.metadata"><platform>windows-x86_64</platform></extension></addon>')
        z.writestr(addon + '/' + addon + '.dll', 'fixture, not a real binary')
        if revision:
            for name in ('SOURCE.md','DISTRIBUTION.md','LICENSE','SOURCE-REVISION.txt'):
                z.writestr(addon+'/'+name,revision)
    return data.getvalue()

class RepositoryTests(unittest.TestCase):
    def test_tvsp_source_and_revision(self):
        entries = json.loads((repo.SOURCE / 'addons.json').read_text())
        entry, = (item for item in entries if item['id'] == 'pvr.tvschedulerpro')
        self.assertEqual(entry['kodi_versions'], ['21', '22'])
        self.assertTrue(entry['source_required'])
        addon = entry['id']
        revision = 'a'*40
        packages = {f'{addon}-1.0.0-Kodi{k}-windows-x64.zip': package(api, addon, revision)
                    for k, api in [('21','8.3.0'), ('22','9.2.0')]}
        packages[addon+'-1.0.0-source.zip'] = b'corresponding source fixture'
        release = {'tag_name': 'v1.0.0', 'target_commitish': revision, 'draft': False, 'prerelease': False,
                   'assets': [{'name': n, 'digest': 'sha256:' + hashlib.sha256(b).hexdigest(), 'size': len(b)}
                              for n, b in packages.items()]}
        def fetch(url):
            if url.endswith('/releases/latest'):
                return json.dumps(release).encode()
            return packages[url.rsplit('/', 1)[-1]]
        with tempfile.TemporaryDirectory() as tmp, patch.object(repo, 'fetch', fetch):
            for k in entry['kodi_versions']:
                target = Path(tmp) / k
                target.mkdir()
                repo.publish_addon(target, entry, k)
                self.assertEqual((target/addon/(addon+'-1.0.0.zip')).read_bytes(),
                                 packages[f'{addon}-1.0.0-Kodi{k}-windows-x64.zip'])
            release['target_commitish'] = 'b'*40
            with self.assertRaisesRegex(ValueError,'source revision'):
                repo.publish_addon(Path(tmp), entry, '21')

    def test_version_specific_package_and_rejection(self):
        packages = {f'{ADDON}-1.0.0-Kodi{k}-windows-x64.zip': package(api)
                    for k, api in [('21', '8.3.0'), ('22', '9.2.0')]}
        release = {'tag_name': 'v1.0.0', 'draft': False, 'prerelease': False,
                   'assets': [{'name': n, 'digest': 'sha256:' + hashlib.sha256(b).hexdigest(), 'size': len(b)}
                              for n, b in packages.items()]}
        def fetch(url):
            if url.endswith('/releases/latest'):
                return json.dumps(release).encode()
            return packages[url.rsplit('/', 1)[-1]]
        with tempfile.TemporaryDirectory() as tmp, patch.object(repo, 'fetch', fetch):
            root = Path(tmp)
            for k in ('21', '22'):
                target = root / k
                target.mkdir()
                repo.publish_addon(target, ENTRY, k)
                expected = packages[f'{ADDON}-1.0.0-Kodi{k}-windows-x64.zip']
                self.assertEqual((target / ADDON / f'{ADDON}-1.0.0.zip').read_bytes(), expected)
            name = f'{ADDON}-1.0.0-Kodi21-windows-x64.zip'
            packages[name] = package('9.2.0')
            for asset in release['assets']:
                if asset['name'] == name:
                    asset.update(digest='sha256:' + hashlib.sha256(packages[name]).hexdigest(), size=len(packages[name]))
            wrong = root / 'wrong'
            wrong.mkdir()
            with self.assertRaisesRegex(ValueError, 'Wrong PVR API'):
                repo.publish_addon(wrong, ENTRY, '21')

if __name__ == '__main__':
    unittest.main()
