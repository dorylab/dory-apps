"""Review data source requests without trusting or executing the submitted project."""
import hashlib
import json
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parent
targets = (('darwin', 'arm64'), ('linux', 'x64'), ('linux', 'arm64'))
web_data_id = 'dory.web-data'
app_id = re.compile(r'(?!local\.)[a-z][a-z0-9-]*(?:\.[a-z][a-z0-9-]*)+')
workflow = '.github/workflows/ci.yml'
# The v6 catalog is parsed as a whole. Reject unsupported features before merging any entry.
capabilities = {'catalog.list', 'catalog.databases', 'schema.read', 'data.scan', 'data.query', 'data.insert',
                'data.update', 'data.delete', 'data.snapshots', 'sql.query', 'sql.execute', 'sql.write'}
sha256 = re.compile(r'[a-f0-9]{64}')


def check(condition, message):
    if not condition:
        raise ValueError(message)


def release_targets(app):
    # The platform set is controlled by this repository, never by the registration request.
    return (('darwin', 'arm64'),) if app == web_data_id else targets


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def version(text):
    check(re.fullmatch(r'(?:0|[1-9][0-9]{0,8})(?:\.(?:0|[1-9][0-9]{0,8})){2}', text), 'Unexpected version')
    return tuple(map(int, text.split('.')))


def validate(app, source, manifest):
    check(set(source) == {'id', 'repository', 'publisher', 'workflow', 'workflowSha256', 'description', 'screenshots'}
          | ({'contractSha256'} if 'backend' in manifest else set()), 'Unexpected registration fields')
    check(app_id.fullmatch(app) and len(app) <= 128 and source['id'] == manifest['id'] == app, 'Invalid app identity')
    check(source['publisher'] == manifest['publisher'] != 'local', 'Publisher changed')
    driver = manifest['driver']
    if app == web_data_id:
        check((source['repository'], source['publisher'], driver['id']) ==
              ('dorylab/web-data', 'dorylab', 'web-data'), 'Unexpected Web Data identity')
    methods, features = driver['methods'], driver['capabilities']
    check(isinstance(methods, list) and len(methods) == len(set(methods)) <= 64, 'Invalid driver methods')
    check(isinstance(features, list) and len(features) == len(set(features)) and set(features) <= capabilities,
          'Invalid driver capabilities')
    for key in (source['publisher'], driver['id'], *driver['methods']):
        check(re.fullmatch(r'[a-zA-Z][a-zA-Z0-9_-]{0,79}', key), 'Invalid key')
    for title in (manifest['name'], driver['name']):
        check(0 < len(title.strip()) <= 120, 'Invalid title')
    if 'minHostVersion' in manifest:
        version(manifest['minHostVersion'])
    version(manifest['version'])
    check(re.fullmatch(r'[a-zA-Z0-9-]+/[a-zA-Z0-9_-][.a-zA-Z0-9_-]*', source['repository']), 'Invalid repository')
    check(source['workflow'] == workflow and sha256.fullmatch(source['workflowSha256']), 'Invalid signing workflow')
    text = source['description']
    check(text.strip() and len(text.encode('utf-16-le')) <= 2000, 'Invalid description')
    screens = source['screenshots']
    check(isinstance(screens, list) and len(screens) == len(set(screens)) <= 12 and all(
        re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]*\.png', name) for name in screens), 'Invalid screenshots')
    check(manifest['type'] == 'datasource' and manifest['schemaVersion'] == 2
          and type(manifest['apiVersion']) is int and manifest['apiVersion'] in (1, 2),
          'Unsupported manifest')
    if 'backend' in manifest:
        check(sha256.fullmatch(source['contractSha256']), 'Invalid backend contract hash')


def load_registry():
    sources = json.loads((root / 'registry.json').read_bytes())
    for app, source in sources.items():
        if source.get('manual') is True:
            check(app != web_data_id, 'Web Data requires attested packages')
            continue
        manifest = json.loads((root / (app + '.manifest.json')).read_bytes())
        pin = source.pop('manifestSha256')
        check(pin == digest(canonical(manifest)), 'Manifest requires approval: ' + app)
        validate(app, source, manifest)
        source['manifestSha256'] = pin
    return sources


def request(app):
    check(app_id.fullmatch(app) and len(app) <= 128, 'Invalid app ID')
    source, manifest = [json.loads((root / 'requests' / (app + '.' + kind + '.json')).read_bytes())
                        for kind in ('registration', 'manifest')]
    validate(app, source, manifest)
    source['manifestSha256'] = digest(canonical(manifest))
    return source, manifest


def approve(sources, token):
    app, _, fingerprint = token.partition('@')
    source, manifest = request(app)
    check(fingerprint == digest(canonical(source)), 'The request changed. Review both files again.')
    if app in sources:
        old = sources[app]
        check(not old.get('manual') and old['publisher'] == source['publisher'], 'Existing identity is reserved')
    return source, manifest


def persist_approval(sources, source, manifest):
    app = source['id']
    sources[app] = source
    (root / (app + '.manifest.json')).write_text(json.dumps(manifest, ensure_ascii=False, indent=4) + '\n')
    (root / 'registry.json').write_text(json.dumps(sources, ensure_ascii=False, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python3 catalog/review.py <app-id>')
    app = sys.argv[1]
    source, manifest = request(app)
    print(json.dumps([source, manifest], indent=2))
    print('Review token:', app + '@' + digest(canonical(source)))
