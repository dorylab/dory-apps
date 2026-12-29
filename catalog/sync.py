"""Refresh the reviewed data sources from attested, versioned GitHub releases."""
import base64
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
import traceback

from review import approve, canonical, check, digest, load_registry, persist_approval, release_targets, root, version


def encode_icon(icon):
    check(icon is None or (icon.startswith(b'\x89PNG\r\n\x1a\n') and len(icon) <= 32768), 'Invalid icon')
    return base64.b64encode(icon).decode() if icon else None


def inspect_archive(path, entry, expected):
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
    check(canonical(manifest) == canonical(expected), 'Manifest or permission changes need review')
    check(manifest.get('backend') == entry.get('backend'), 'Backend changes need review')
    if 'backend' in entry:
        check('backend/index.js' in hashes and hashes.get('backend/contract.json') == entry['contractSha256'],
              'Backend contract changes need review')
    check(json.loads(files['assets/dory-target.json']) == {k: entry[k] for k in ('platform', 'arch')}, 'Wrong target')
    check('driver/index.cjs' in hashes and 'frontend/out/index.html' in hashes, 'Incomplete package')
    content = ''.join(json.dumps([n, hashes[n]], separators=(',', ':')) + '\n' for n in sorted(hashes))
    return digest(content.encode()), encode_icon(files.get('assets/icon.png'))


def entry_for(source, manifest, platform, arch):
    driver = manifest['driver']
    entry = {k: manifest[k] for k in ('id', 'type', 'name', 'publisher', 'version', 'apiVersion', 'minHostVersion', 'backend')
             if k in manifest}
    if 'contractSha256' in source:
        entry['contractSha256'] = source['contractSha256']
    entry.update(platform=platform, arch=arch, description=source['description'], driverId=driver['id'],
                 driverName=driver['name'], capabilities=driver['capabilities'], methods=driver['methods'])
    return entry


def verify_origin(source, sha):
    check(re.fullmatch('[0-9a-f]{40}', sha), 'Expected a pinned release commit')
    path = f"repos/{source['repository']}/contents/{source['workflow']}?ref={sha}"
    workflow = subprocess.check_output(['gh', 'api', '-H', 'Accept: application/vnd.github.raw+json', path])
    check(digest(workflow) == source['workflowSha256'], 'Release workflow changed. Review the source again.')


def load_release(source, release, reviewed):
    repo, app, tag = source['repository'], source['id'], release['tag_name']
    sha = release['target_commitish']
    verify_origin(source, sha)
    manifest = {**reviewed, 'version': tag[1:]}
    base = 'https://github.com/' + repo + '/releases/download/' + tag + '/'
    assets = {a['name']: a for a in release['assets']}
    screens = [base + name for name in source['screenshots']]
    check(all(0 < assets[name]['size'] <= 8 * 1024**2 for name in source['screenshots']), 'Invalid screenshot')
    packages = []
    for platform, arch in release_targets(app):
        entry = entry_for(source, manifest, platform, arch)
        filename = f"{app}-{manifest['version']}-{platform}-{arch}.doryapp"
        check(0 < assets[filename]['size'] <= 256 * 1024**2, 'Invalid package size')
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / filename
            subprocess.run(['gh', 'release', 'download', tag, '-R', repo, '-p', filename, '-D', temp], check=True)
            check(path.stat().st_size == assets[filename]['size'], 'Package changed')
            subprocess.run(['gh', 'attestation', 'verify', str(path), '--repo', repo,
                            '--signer-workflow', repo + '/' + source['workflow'],
                            '--deny-self-hosted-runners', '--source-ref', 'refs/heads/main',
                            '--source-digest', sha], check=True)
            content, icon = inspect_archive(path, entry, manifest)
            entry.update(size=path.stat().st_size, sha256=digest(path.read_bytes()), contentSha256=content,
                         url=base + filename, changelog='https://github.com/' + repo + '/releases/tag/' + tag)
            artwork = dict(id=app, sha256=entry['sha256'], screenshots=screens)
            if icon:
                artwork['icon'] = icon
            if screens:
                entry['screenshot'] = screens[0]
            packages.append((entry, artwork))
    return packages


def retain_catalog_media(packages, entries, media):
    # Only carry forward repository artwork for the same app, driver and target.
    # Never inherit another release's package icon or publisher-hosted screenshots.
    previous = {(e['id'], e['driverId'], e['platform'], e['arch']): e['sha256'] for e in entries}
    images = {(m['id'], m['sha256']): m for m in media['apps']}
    for entry, artwork in packages:
        driver = entry['driverId']
        sha = previous.get((entry['id'], driver, entry['platform'], entry['arch']))
        old = images.get((entry['id'], sha))
        if not old or not re.fullmatch(r'[a-zA-Z][a-zA-Z0-9_-]{0,79}', driver):
            continue
        icon = root.resolve() / 'media' / driver / 'icon.png'
        if 'icon' not in artwork and icon.is_file():
            check(icon.resolve() == icon and icon.stat().st_size <= 32768, 'Invalid catalog icon')
            artwork['icon'] = encode_icon(icon.read_bytes())
        screens = old['screenshots']
        pattern = (r'https://raw\.githubusercontent\.com/dorylab/dory-apps/catalog-[1-9][0-9]*/catalog/media/'
                   + re.escape(driver) + r'/[a-zA-Z0-9][a-zA-Z0-9._-]*\.png')
        if (not artwork['screenshots'] and 0 < len(screens) == len(set(screens)) <= 12
                and all(re.fullmatch(pattern, url) for url in screens)):
            artwork['screenshots'] = screens
            entry['screenshot'] = screens[0]


def sync(catalog, media, sources, approved=None):
    notes = []
    pending = {approved[0]['id']: approved[0]} if approved else sources
    for app, source in pending.items():
        if source.get('manual'):
            continue
        repo = source['repository']
        release = json.loads(subprocess.check_output(['gh', 'api', 'repos/' + repo + '/releases/latest']))
        entries = [e for e in catalog['apps'] if e['id'] == app]
        tag = release['tag_name']
        check(tag.startswith('v') and not release.get('draft') and not release.get('prerelease'), 'Unexpected release')
        new = version(tag[1:])
        if entries and new <= max(version(e['version']) for e in entries):
            check(not approved, 'Bump the release version before requesting review')
            continue
        manifest = approved[1] if approved else json.loads((root / (app + '.manifest.json')).read_bytes())
        if approved:
            check(tag == 'v' + manifest['version'], 'Release changed since review')
        check(all(e['id'] == app or e.get('driverId', '').lower() != manifest['driver']['id'].lower()
                  for e in catalog['apps']), 'Driver ID already in use')
        check(len(catalog['apps']) - len(entries) + len(release_targets(app)) <= 1000, 'Catalog capacity exceeded')
        packages = load_release(source, release, manifest)
        retain_catalog_media(packages, entries, media)
        # Replace one complete platform set only after every required build has passed.
        for doc, rows in zip((catalog, media), zip(*packages)):
            doc['apps'] = [row for row in doc['apps'] if row['id'] != app] + list(rows)
        notes.append(f"[{app} {tag[1:]}](https://github.com/{repo}/releases/tag/{tag})")
    return notes


def refresh(catalog, media, sources, approved=None):
    if approved:
        return sync(catalog, media, sources, approved)
    # A broken release or a pending permission review must not block another publisher.
    updates, blocked = [], []
    for app, source in sources.items():
        try:
            updates.extend(sync(catalog, media, {app: source}))
        except (KeyError, TypeError, ValueError, OSError, tarfile.TarError, subprocess.CalledProcessError):
            traceback.print_exc()
            print(f'::warning::Retained the current catalog entry for {app}')
            blocked.append(app)
    check(updates or not blocked, 'Release checks failed for ' + ', '.join(blocked))
    return updates


if __name__ == '__main__':
    paths = [root / ('catalog' + suffix + '-v6.json') for suffix in ('', '-media')]
    docs = [json.loads(path.read_bytes()) for path in paths]
    # App Kit ZIPs are published with --latest=false. Follow the same endpoint as the host.
    live = subprocess.check_output(['gh', 'api', 'repos/{owner}/{repo}/releases/latest', '--jq', '.tag_name'],
                                   text=True).strip()
    sources = load_registry()
    token = os.environ.get('REVIEW_TOKEN', '')
    if live == 'catalog-' + str(docs[0]['revision']):
        approved = approve(sources, token) if token else None
        updates = refresh(*docs, sources, approved)
        if updates:
            if approved:
                persist_approval(sources, *approved)
            for path, doc in zip(paths, docs):
                doc['revision'] += 1
                path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + '\n')
            (root / 'notes.md').write_text('\n\n'.join(updates) + '\n')
    else:
        check(not token, 'Finish publishing the pending catalog revision before reviewing another app')
    with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
        print('publish=' + str(live != 'catalog-' + str(docs[0]['revision'])).lower(), file=output)
