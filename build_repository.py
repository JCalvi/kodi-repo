import hashlib
import html
import io
import json
import os
import re
import sys
import time
from pathlib import Path, PurePosixPath
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

SOURCE = Path(__file__).resolve().parent


def fetch(url):
    request = Request(url, headers={'User-Agent': 'JCalvi-Kodi-Repository'})
    token = os.environ.get('KODI_GITHUB_TOKEN')
    endpoint = urlsplit(url)
    if token and endpoint.scheme == 'https' and endpoint.netloc == 'api.github.com':
        request.add_unredirected_header('Authorization', f'Bearer {token}')
    with urlopen(request, timeout=60) as response:
        return response.read()


def publish_addon(site, entry, kodi=None):
    addon_id = entry['id']
    repository = entry['repository']
    if not re.fullmatch(r'[a-zA-Z0-9_.-]+', addon_id) or addon_id in {'.', '..'}:
        raise ValueError(f'Invalid add-on ID: {addon_id}')
    if not re.fullmatch(r'JCalvi/[a-zA-Z0-9_.-]+', repository):
        raise ValueError(f'Expected a JCalvi GitHub repository: {repository}')

    # A first release may be publishing while this catalog build starts.
    # Fail closed if it never becomes available; the current Pages site stays live.
    for attempt in range(24):
        try:
            release = json.loads(fetch(f'https://api.github.com/repos/{repository}/releases/latest'))
            break
        except HTTPError as error:
            if error.code != 404 or not entry.get('kodi_versions') or attempt == 23:
                raise
            print(f'Waiting for first stable release of {repository}', flush=True)
            time.sleep(15)
    tag = release['tag_name']
    if not re.fullmatch(r'v?\d+(?:\.\d+)+', tag) or release['draft'] or release['prerelease']:
        raise ValueError(f'{repository} has no supported stable release: {tag}')
    version = tag.removeprefix('v')
    if entry.get('source_required'):
        source_name = f'{addon_id}-{version}-source.zip'
        source_asset, = (asset for asset in release['assets'] if asset['name'] == source_name)
        if not source_asset.get('digest', '').startswith('sha256:') or source_asset.get('size', 0) <= 0:
            raise ValueError(f'Missing verified corresponding source: {source_name}')
    filename = f'{addon_id}-{version}.zip'
    asset_name = filename if kodi is None else f'{addon_id}-{version}-Kodi{kodi}-windows-x64.zip'
    asset, = (asset for asset in release['assets'] if asset['name'] == asset_name)
    package = fetch(f'https://github.com/{repository}/releases/download/{tag}/{asset_name}')
    digest = f'sha256:{hashlib.sha256(package).hexdigest()}'
    if digest != asset.get('digest') or len(package) != asset['size']:
        raise ValueError(f'GitHub asset integrity check failed for {filename}')

    directory = site / addon_id
    directory.mkdir()
    with ZipFile(io.BytesIO(package)) as archive:
        if archive.testzip() is not None:
            raise ValueError(f'Corrupt ZIP: {filename}')
        manifest = ET.fromstring(archive.read(f'{addon_id}/addon.xml'))
        if manifest.tag != 'addon' or manifest.get('id') != addon_id or manifest.get('version') != version:
            raise ValueError(f'ZIP manifest does not match {filename}')
        for extension in manifest.findall('extension'):
            for key, library in extension.attrib.items():
                if key == 'library' or key.startswith('library_'):
                    archive.getinfo(f'{addon_id}/{library}')
        if kodi is not None:
            api = manifest.find("./requires/import[@addon='kodi.binary.instance.pvr']")
            if api is None or api.get('version') != {'21': '8.3.0', '22': '9.2.0'}[kodi]:
                raise ValueError(f'Wrong PVR API for Kodi {kodi}: {asset_name}')
            if manifest.findtext("./extension[@point='xbmc.addon.metadata']/platform") != 'windows-x86_64':
                raise ValueError(f'Wrong platform: {asset_name}')
        if entry.get('source_required'):
            archive.getinfo(f'{addon_id}/SOURCE.md')
            archive.getinfo(f'{addon_id}/DISTRIBUTION.md')
            archive.getinfo(f'{addon_id}/LICENSE')
            revision = archive.read(f'{addon_id}/SOURCE-REVISION.txt').decode('ascii').strip()
            if not re.fullmatch(r'[a-f0-9]{40}', revision) or revision != release.get('target_commitish'):
                raise ValueError('Package source revision does not match release')
        metadata = manifest.find("./extension[@point='xbmc.addon.metadata']")
        assets = {node.text for node in metadata.findall('assets/*')} if metadata is not None else set()
        assets.update(('icon.png', 'fanart.jpg', 'changelog.txt'))
        members = set(archive.namelist())
        for asset_path in sorted(assets - {None, ''}):
            path = PurePosixPath(asset_path)
            if path.is_absolute() or '..' in path.parts or '\\' in asset_path:
                raise ValueError(f'Invalid asset path in {filename}: {asset_path}')
            member = f'{addon_id}/{path.as_posix()}'
            if member in members:
                name = f'changelog-{version}.txt' if path.as_posix() == 'changelog.txt' else path
                target = directory / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(member))

    (directory / filename).write_bytes(package)
    print(f'Published {filename}')
    return manifest


def write_index(site, index):
    ET.indent(index)
    index_xml = ET.tostring(index, encoding='utf-8', xml_declaration=True)
    (site / 'addons.xml').write_bytes(index_xml)
    (site / 'addons.xml.sha256').write_text(hashlib.sha256(index_xml).hexdigest() + '\n', encoding='ascii')


def main():
    site = Path(sys.argv[1])
    site.mkdir(parents=True, exist_ok=True)
    repository = ET.parse(SOURCE / 'repository.xml').getroot()
    repo_id = repository.attrib['id']
    repo_zip = f'{repo_id}-{repository.attrib["version"]}.zip'
    repo_directory = site / repo_id
    repo_directory.mkdir()
    with ZipFile(repo_directory / repo_zip, 'w') as archive:
        archive.writestr(ZipInfo(f'{repo_id}/addon.xml'), (SOURCE / 'repository.xml').read_bytes(), ZIP_DEFLATED)

    # Kodi lists HTTP files when the link text matches the relative filename.
    (site / repo_zip).write_bytes((repo_directory / repo_zip).read_bytes())

    index = ET.Element('addons')
    index.append(repository)
    entries = json.loads((SOURCE / 'addons.json').read_text(encoding='utf-8'))
    for entry in entries:
        if not entry.get('kodi_versions'):
            index.append(publish_addon(site, entry))
    write_index(site, index)
    binary_available = []
    for kodi in ('21', '22'):
        target = site / ('kodi' + kodi)
        target.mkdir()
        binary_index = ET.Element('addons')
        for entry in entries:
            if kodi in entry.get('kodi_versions', []):
                addon = publish_addon(target, entry, kodi)
                binary_index.append(addon)
                binary_available.append((kodi, addon, entry))
        write_index(target, binary_index)

    available = ''.join(
        f'<li>{html.escape(addon.attrib["name"])} {html.escape(addon.attrib["version"])}</li>'
        for addon in index if addon.get('id') != repo_id
    )
    for kodi, addon, entry in binary_available:
        addon_id, version = addon.get('id'), addon.get('version')
        asset = f'kodi{kodi}/{addon_id}/{addon_id}-{version}.zip'
        source_url = f'https://github.com/{entry["repository"]}/releases/tag/v{version}'
        available += (
            f'<li>{html.escape(addon.get("name"))} {html.escape(version)} '
            f'(Kodi {kodi}, Windows x64) — <a href="{html.escape(asset)}">ZIP</a> '
            f'· <a href="{html.escape(source_url)}">Release and corresponding source</a></li>'
        )
    (site / 'index.html').write_text(f'''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>JCalvi Kodi Repository</title>
<main>
  <h1>JCalvi Kodi Repository</h1>
  <p>Repository installer</p>
  <p><a href="{repo_zip}">{repo_zip}</a></p>
  <p>In Kodi, open <strong>Settings → File manager → Add source</strong>, enter
  <code>https://jcalvi.github.io/kodi-repo/</code>, and name it JCalvi.</p>
  <p>Open <strong>Add-ons → Install from zip file → JCalvi</strong> and select
  the repository ZIP. You can also download the ZIP above and select it from
  local storage.</p>
  <p>Then open <strong>Install from repository → JCalvi Kodi Repository</strong>.
  To enable automatic updates, open <strong>Settings → System → Add-ons → Updates</strong>.</p>
  <h2>Available add-ons</h2>
  <ul>{available}</ul>
</main>
</html>
''', encoding='utf-8')


if __name__ == '__main__':
    main()
