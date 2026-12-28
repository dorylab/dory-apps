"""Refresh only allowlisted Studio builds from the main-branch release workflow."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile

root = Path(__file__).parent


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def version(text):
    check(re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', text), 'Unexpected version')
    return tuple(map(int, text.split('.')))


def inspect_archive(path, entry, release):
    hashes = {}
    files = {}
    total = 0
    with tarfile.open(path, 'r:gz') as archive:
        for item in archive:
            if item.isdir():
                continue
            name = item.name
            total += item.size
            check(item.isfile() and item.size <= 384 * 1024**2 and total <= (640 if 'backend' in entry else 256) * 1024**2 and name.isascii()
                  and name not in hashes and not {'', '.', '..'}.intersection(name.split('/'))
                  and (name == 'dory.manifest.json'
                       or ('backend' in entry and name in ('backend/index.js', 'backend/contract.json'))
                       or name.startswith(('assets/', 'driver/', 'frontend/out/'))),
                  'Invalid package file')
            data = archive.extractfile(item).read()
            hashes[name] = digest(data)
            if name in ('dory.manifest.json', 'assets/dory-target.json', 'assets/icon.png'):
                files[name] = data
    manifest = json.loads(files['dory.manifest.json'])
    manifest['version'] = version(manifest['version'])
    expected = json.loads((root / (entry['id'] + '.manifest.json')).read_bytes())
    expected['version'] = version(release)
    check(manifest == expected, 'Manifest or permission changes need review')
    check(manifest.get('backend') == entry.get('backend'), 'Backend changes need review')
    if 'backend' in entry:
        check('backend/index.js' in hashes and hashes.get('backend/contract.json') == entry['contractSha256'],
              'Backend contract changes need review')
    driver = manifest['driver']
    check(driver['id'] == entry['driverId'] and driver['name'] == entry['driverName'], 'Driver identity changed')
    entry.update(capabilities=driver['capabilities'], methods=driver['methods'])
    check(json.loads(files['assets/dory-target.json']) == {k: entry[k] for k in ('platform', 'arch')}, 'Wrong target')
    check('driver/index.cjs' in hashes and 'frontend/out/index.html' in hashes, 'Incomplete package')
    content = ''.join(json.dumps([n, hashes[n]], separators=(',', ':')) + '\n' for n in sorted(hashes))
    return digest(content.encode()), base64.b64encode(files['assets/icon.png']).decode()


def sync(catalog, media):
    notes = []
    for name in ('elasticsearch-studio', 'mongodb-studio', 'lancedb-studio'):
        repo = 'dorylab/' + name
        release = json.loads(subprocess.check_output(['gh', 'api', 'repos/' + repo + '/releases/latest']))
        entries = [e for e in catalog['apps'] if e['id'] == 'dory.' + name]
        tag = release['tag_name']
        check(tag.startswith('v') and len(entries) == 3, 'Unexpected release')
        new = tag[1:]
        if version(new) <= max(version(e['version']) for e in entries):
            continue
        sha = release['target_commitish']
        check(re.fullmatch('[0-9a-f]{40}', sha), 'Expected a pinned release commit')
        base = 'https://github.com/' + repo + '/releases/download/' + tag + '/'
        assets = {a['name']: a for a in release['assets']}
        with tempfile.TemporaryDirectory() as temp:
            for entry in entries:
                filename = f"{entry['id']}-{new}-{entry['platform']}-{entry['arch']}.doryapp"
                check(assets[filename]['size'] <= 256 * 1024**2, 'Package too large')
                path = Path(temp) / filename
                subprocess.run(['gh', 'release', 'download', tag, '-R', repo, '-p', filename, '-D', temp], check=True)
                subprocess.run(['gh', 'attestation', 'verify', str(path), '--repo', repo,
                                '--signer-workflow', repo + '/.github/workflows/ci.yml',
                                '--deny-self-hosted-runners', '--source-ref', 'refs/heads/main',
                                '--source-digest', sha], check=True)
                content, icon = inspect_archive(path, entry, new)
                artwork = next(a for a in media['apps'] if a['id'] == entry['id'] and a['sha256'] == entry['sha256'])
                screens = [base + Path(url).name for url in artwork['screenshots']]
                check(all(assets[Path(url).name]['size'] <= 8 * 1024**2 for url in screens), 'Invalid screenshot')
                entry.update(version=new, size=path.stat().st_size, sha256=digest(path.read_bytes()),
                             contentSha256=content, url=base + filename, screenshot=screens[0],
                             changelog='https://github.com/' + repo + '/releases/tag/' + tag)
                artwork.update(icon=icon, sha256=entry['sha256'], screenshots=screens)
        notes.append(f"[{entries[0]['name']} {new}](https://github.com/{repo}/releases/tag/{tag})")
    return notes


if __name__ == '__main__':
    paths = [root / ('catalog' + suffix + '-v6.json') for suffix in ('', '-media')]
    bootstrap = not any(path.exists() for path in paths)
    inputs = [root / path.name.replace('-v6', '-v5') for path in paths] if bootstrap else paths
    docs = [json.loads(path.read_bytes()) for path in inputs]
    live = subprocess.check_output(['gh', 'release', 'view', '--json', 'tagName', '--jq', '.tagName'], text=True).strip()
    if live == 'catalog-' + str(docs[0]['revision']):
        updates = sync(*docs)
        if bootstrap:
            check(len(updates) == 3, 'Wait for all three initial record driver releases')
        if updates:
            for path, doc in zip(paths, docs):
                doc['revision'] += 1
                path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + '\n')
            (root / 'notes.md').write_text('\n\n'.join(updates) + '\n')
    with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
        print('publish=' + str(live != 'catalog-' + str(docs[0]['revision'])).lower(), file=output)
