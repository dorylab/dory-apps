import copy
import io
import json
from pathlib import Path
import tempfile
import tarfile
import unittest
from unittest.mock import patch

import review
import sync


class RegistrationTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.source = dict(id='example.orders', publisher='example', repository='example/orders',
                           workflow=review.workflow, workflowSha256=review.digest(b'build and attest'),
                           description='Orders data source', screenshots=[])
        self.manifest = dict(id='example.orders', type='datasource', name='Orders', publisher='example',
                             version='1.0.0', minHostVersion='0.44.0', apiVersion=2, schemaVersion=2,
                             driver=dict(id='orders', name='Orders', capabilities=[
                                 'catalog.list', 'schema.read', 'data.scan', 'data.query'], methods=[]))
        for module in (sync, review):
            change = patch.object(module, 'root', self.root)
            change.start()
            self.addCleanup(change.stop)
        (self.root / 'registry.json').write_text('{}')
        (self.root / 'requests').mkdir()
        self.submit()
        self.app = self.source['id']
        self.token = self.app + '@' + review.digest(review.canonical(review.request(self.app)[0]))

    def submit(self):
        for kind, data in (('registration', self.source), ('manifest', self.manifest)):
            (self.root / 'requests' / (self.source['id'] + '.' + kind + '.json')).write_text(json.dumps(data))

    def test_submission_is_inert_until_review_of_exact_request(self):
        self.assertEqual(review.load_registry(), {})
        source, manifest = review.approve({}, self.token)
        self.assertEqual(review.load_registry(), {})
        self.manifest['driver']['capabilities'].append('data.insert')
        self.submit()
        with self.assertRaisesRegex(ValueError, 'request changed'):
            review.approve({}, self.token)
        self.manifest = manifest
        self.source['repository'] = 'example/other'
        self.submit()
        with self.assertRaisesRegex(ValueError, 'request changed'):
            review.approve({}, self.token)
        review.persist_approval({}, source, manifest)
        self.assertEqual(review.load_registry(), {self.app: source})
        with self.assertRaisesRegex(ValueError, 'Invalid app ID'):
            review.request('../example.orders')

    @patch('sys.stdout', new_callable=io.StringIO)
    @patch('sync.traceback.print_exc')
    @patch('sync.sync')
    def test_blocked_release_does_not_stop_other_apps(self, process, trace, output):
        sources = {'example.orders': {}, 'example.products': {}}
        process.side_effect = [ValueError('review required'), ['products 1.1.0']]
        self.assertEqual(sync.refresh({}, {}, sources), ['products 1.1.0'])
        trace.assert_called_once()
        self.assertIn('example.orders', output.getvalue())

    def test_incompatible_capabilities_are_rejected_before_approval(self):
        self.manifest['driver']['capabilities'].append('data.unknown')
        self.submit()
        with self.assertRaisesRegex(ValueError, 'Invalid driver capabilities'):
            review.request(self.app)

    def release(self, tag='v1.0.0'):
        self.archives = {}
        assets = []
        for platform, arch in review.release_targets(self.app):
            name = f'{self.app}-{tag[1:]}-{platform}-{arch}.doryapp'
            path = self.root / name
            with tarfile.open(path, 'w:gz') as tar:
                for key, data in {
                    'dory.manifest.json': json.dumps({**self.manifest, 'version': tag[1:]}).encode(),
                    'assets/dory-target.json': json.dumps(dict(platform=platform, arch=arch)).encode(),
                    'driver/index.cjs': b'driver', 'frontend/out/index.html': b'<!doctype html>'
                }.items():
                    item = tarfile.TarInfo(key)
                    item.size = len(data)
                    tar.addfile(item, io.BytesIO(data))
            self.archives[name] = path.read_bytes()
            assets.append(dict(name=name, size=path.stat().st_size))
        return dict(tag_name=tag, target_commitish='a' * 40, assets=assets)

    def github(self, args, check):
        self.assertTrue(check)
        if args[1] == 'release':
            name = args[args.index('-p') + 1]
            (Path(args[-1]) / name).write_bytes(self.archives[name])
            return
        self.assertEqual(args[1:3], ['attestation', 'verify'])
        self.assertIn(self.source['repository'] + '/.github/workflows/ci.yml', args)
        self.assertIn('refs/heads/main', args)
        self.assertIn('a' * 40, args)
        self.assertIn('--deny-self-hosted-runners', args)

    def web_data(self):
        self.app = 'dory.web-data'
        self.source.update(id=self.app, repository='dorylab/web-data', publisher='dorylab')
        self.manifest.update(id=self.app, publisher='dorylab')
        self.manifest['driver']['id'] = 'web-data'
        self.submit()
        self.token = self.app + '@' + review.digest(review.canonical(review.request(self.app)[0]))

    def test_web_data_exception_is_bound_to_the_reviewed_identity(self):
        self.web_data()
        for fields, key in [(self.source, 'repository'), (self.source, 'publisher'),
                            (self.manifest['driver'], 'id')]:
            original = fields[key]
            fields[key] = 'other'
            self.submit()
            with self.assertRaises(ValueError):
                review.request(self.app)
            fields[key] = original
        (self.root / 'registry.json').write_text(json.dumps({self.app: {'manual': True}}))
        with self.assertRaisesRegex(ValueError, 'attested packages'):
            review.load_registry()
        self.source['targets'] = ['darwin/arm64']
        self.submit()
        with self.assertRaisesRegex(ValueError, 'registration fields'):
            review.request(self.app)

    @patch('subprocess.run')
    @patch('subprocess.check_output')
    def test_web_data_requires_one_attested_apple_silicon_archive(self, api, gh):
        self.web_data()
        gh.side_effect = self.github
        source, manifest = review.approve({}, self.token)
        catalog, media = {'apps': []}, {'apps': []}
        release = self.release()
        api.side_effect = [json.dumps(release), b'build and attest']
        self.assertTrue(sync.sync(catalog, media, {}, (source, manifest)))
        self.assertEqual([(a['platform'], a['arch']) for a in catalog['apps']], [('darwin', 'arm64')])
        self.assertEqual(len(media['apps']), 1)
        self.assertEqual(gh.call_count, 2)
        review.persist_approval({}, source, manifest)
        previous = copy.deepcopy((catalog, media))
        release = self.release('v1.1.0')
        release['assets'][0]['name'] = 'dory.web-data-1.1.0-linux-arm64.doryapp'
        api.side_effect = [json.dumps(release), b'build and attest']
        with self.assertRaises(KeyError):
            sync.sync(catalog, media, review.load_registry())
        self.assertEqual((catalog, media), previous)

    @patch('subprocess.run')
    @patch('subprocess.check_output')
    def test_three_platform_onboarding_and_compatible_update(self, api, gh):
        gh.side_effect = self.github
        source, manifest = review.approve({}, self.token)
        catalog, media = {'apps': []}, {'apps': []}
        api.side_effect = [json.dumps(self.release()), b'build and attest']
        self.assertTrue(sync.sync(catalog, media, {}, (source, manifest)))
        self.assertEqual(len(catalog['apps']), 3)
        self.assertEqual(len(media['apps']), 3)
        self.assertTrue(all(item['screenshots'] == [] for item in media['apps']))
        self.assertEqual(gh.call_count, 6)
        review.persist_approval({}, source, manifest)
        api.side_effect = [json.dumps(self.release('v1.1.0')), b'build and attest']
        self.assertTrue(sync.sync(catalog, media, review.load_registry()))
        self.assertEqual({a['version'] for a in catalog['apps']}, {'1.1.0'})
        self.assertEqual(len(catalog['apps']), 3)
        self.assertEqual(len(media['apps']), 3)
        expected = copy.deepcopy((catalog, media))
        for filename, reason in [('workflow', 'workflow changed'), ('manifest', 'permissions? changes')]:
            self.manifest['driver']['capabilities'] = ['catalog.list', 'data.insert']
            api.side_effect = [json.dumps(self.release('v1.2.0')), b'different' if filename == 'workflow' else b'build and attest']
            with self.assertRaisesRegex(ValueError, reason):
                sync.sync(catalog, media, review.load_registry())
            self.assertEqual((catalog, media), expected)

    @patch('subprocess.run')
    @patch('subprocess.check_output')
    def test_missing_or_unverified_archive_prevents_registration(self, api, gh):
        approved = review.approve({}, self.token)
        gh.side_effect = self.github
        catalog, media = {'apps': []}, {'apps': []}
        release = self.release()
        release['assets'].pop()
        api.side_effect = [json.dumps(release), b'build and attest']
        with self.assertRaises(KeyError):
            sync.sync(catalog, media, {}, approved)
        self.assertFalse(catalog['apps'])
        self.assertFalse(media['apps'])
        self.assertFalse(review.load_registry())

        def reject_attestation(args, check):
            if args[1] == 'attestation':
                raise RuntimeError('untrusted source')
            self.github(args, check)

        gh.side_effect = reject_attestation
        api.side_effect = [json.dumps(self.release()), b'build and attest']
        with self.assertRaisesRegex(RuntimeError, 'untrusted source'):
            sync.sync(catalog, media, {}, approved)
        self.assertFalse(catalog['apps'])
        self.assertFalse(media['apps'])
        self.assertFalse(review.load_registry())


if __name__ == '__main__':
    unittest.main()
