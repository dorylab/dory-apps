import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

const read = name => JSON.parse(readFileSync('out/' + name + '.json'));
const catalog = read('catalog-v6');
const media = read('catalog-media-v6');
assert.equal(catalog.schemaVersion, 2);
assert.equal(media.schemaVersion, 2);
assert(Number.isSafeInteger(catalog.revision) && catalog.revision >= 11);
assert.equal(catalog.revision, media.revision);
const targets = new Set();
const registry = JSON.parse(readFileSync('catalog/registry.json'));
const driverIds = new Map();
for (const app of catalog.apps) {
    const target = [app.id, app.platform, app.arch].join('/');
    assert(!targets.has(target));
    targets.add(target);
    assert(Object.hasOwn(registry, app.id));
    const source = registry[app.id];
    assert.equal(app.publisher, source.publisher);
    if (app.id === 'dory.web-data') {
        assert(!source.manual);
        assert.equal(source.repository, 'dorylab/web-data');
        assert.equal(app.publisher, 'dorylab');
        assert.equal(app.driverId, 'web-data');
        assert.equal(target, 'dory.web-data/darwin/arm64');
    }
    const base = 'https://github.com/' + source.repository + '/releases/download/';
    assert(app.url.startsWith(base));
    if (!source.manual) {
        const expected = JSON.parse(readFileSync('catalog/' + app.id + '.manifest.json'));
        const file = [app.id, app.version, app.platform, app.arch].join('-') + '.doryapp';
        assert.equal(app.url, base + 'v' + app.version + '/' + file);
        assert.equal(app.type, 'datasource');
        for (const field of ['name', 'apiVersion', 'minHostVersion', 'backend']) {
            assert.deepEqual(app[field], expected[field]);
        }
        assert.equal(app.contractSha256, source.contractSha256);
        assert.equal(app.driverId, expected.driver.id);
        assert.equal(app.driverName, expected.driver.name);
        assert.deepEqual(app.capabilities, expected.driver.capabilities);
        assert.deepEqual(app.methods, expected.driver.methods);
    }
    if (app.type === 'datasource') {
        const id = app.driverId.toLowerCase();
        assert(!driverIds.has(id) || driverIds.get(id) === app.id, 'Conflicting driver IDs');
        driverIds.set(id, app.id);
    }
    assert.equal(new URL(app.url).href, app.url);
    assert(/^[a-f0-9]{64}$/.test(app.contentSha256));
    assert(media.apps.some(m => m.id === app.id && m.sha256 === app.sha256));
    assert(app.size > 0 && app.size <= 256 * 1024 * 1024);
    const response = await fetch(app.url, { signal: AbortSignal.timeout(180000) });
    assert(response.ok, app.url);
    const hash = createHash('sha256');
    let size = 0;
    for await (const chunk of response.body) {
        size += chunk.length;
        assert(size <= app.size);
        hash.update(chunk);
    }
    assert.equal(size, app.size);
    assert.equal(hash.digest('hex'), app.sha256);
    console.log('Verified', target, app.version);
}
for (const id of Object.keys(registry)) {
    assert(targets.has(id + '/darwin/arm64'));
    if (id !== 'dory.web-data') {
        assert(targets.has(id + '/linux/x64'));
        assert(targets.has(id + '/linux/arm64'));
    }
}
