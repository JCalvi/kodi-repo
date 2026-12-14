"""Offline checks for the shared feed and version-specific PVR packages."""
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import build_repository as builder


class TestFeeds(unittest.TestCase):
    def build(self, wrong=False):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            site = root / 'site'
            (root / 'repository.xml').write_bytes((builder.SOURCE / 'repository.xml').read_bytes())
            entries = [dict(id='plugin.demo', repository='JCalvi/common'),
                       dict(id='pvr.demo', repository='JCalvi/client', format='windows-x64-pvr')]
            (root / 'addons.json').write_text(json.dumps(entries))
            files = {}
            for entry in entries:
                key = entry['id']
                assets = []
                for major in (builder.PVR_APIS if key == 'pvr.demo' else [None]):
                    extra = ''
                    suffix = ''
                    buf = io.BytesIO()
                    with ZipFile(buf, 'w') as z:
                        if major:
                            api = '0' if wrong else builder.PVR_APIS[major]
                            suffix = f'-Kodi{major}-windows-x64'
                            extra = (f'<requires><import addon="kodi.binary.instance.pvr" version="{api}"/></requires>'
                                     f'<extension point="kodi.pvrclient" library_windows="{key}.dll"/>'
                                     '<extension point="xbmc.addon.metadata"><platform>windows-x86_64</platform></extension>')
                            z.writestr(f'{key}/{key}.dll', major)
                        z.writestr(f'{key}/addon.xml', f'<addon id="{key}" version="1.0" name="demo">{extra}</addon>')
                    name = f'{key}-1.0{suffix}.zip'
                    files[name] = buf.getvalue()
                    assets.append(dict(name=name, size=len(files[name]), digest='sha256:'+hashlib.sha256(files[name]).hexdigest()))
                files[entry['repository']] = json.dumps(dict(tag_name='v1.0', draft=False, prerelease=False, assets=assets))

            def fetch(url):
                return files[url.split('/repos/')[1].split('/releases/')[0] if '/repos/' in url else url.split('/')[-1]]

            with patch.object(builder, 'SOURCE', root), patch.object(builder, 'fetch', fetch), patch('sys.argv', ['build', str(site)]):
                builder.main()
            for folder in [site, site/'kodi21', site/'kodi22']:
                data = (folder/'addons.xml').read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), (folder/'addons.xml.sha256').read_text().strip())
                ids = [item.get('id') for item in ET.fromstring(data)]
                if folder == site:
                    self.assertEqual(ids, ['repository.jcalvi', 'plugin.demo'])
                else:
                    self.assertEqual(ids, ['pvr.demo'])
                    with ZipFile(folder/'pvr.demo/pvr.demo-1.0.zip') as z:
                        self.assertEqual(z.read('pvr.demo/pvr.demo.dll').decode(), folder.name[-2:])

    def test_repository_routing(self):
        def version(s):
            return tuple(map(int, s.split('.')))
        dirs = ET.parse(builder.SOURCE / 'repository.xml').findall("./extension/dir")
        for api, expected in [('21.3.0', 'kodi21'), ('21.90.902', 'kodi22'), ('22.0.0', 'kodi22')]:
            active = [d.findtext('datadir') for d in dirs
                      if version(d.get('minversion')) <= version(api) <= version(d.get('maxversion', '999.0.0'))]
            self.assertEqual(len(active), 2)
            self.assertEqual(active[1], active[0] + expected + '/')

    def test_split(self):
        self.build()

    def test_reject_wrong_api(self):
        with self.assertRaisesRegex(ValueError, 'PVR API'):
            self.build(True)


if __name__ == '__main__':
    unittest.main()

