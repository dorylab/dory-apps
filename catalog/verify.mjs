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
const repositories = new Map([
    ['dory.discover', 'dory-apps'],
    ['dory.lancedb-studio', 'lancedb-studio'],
    ['dory.elasticsearch-studio', 'elasticsearch-studio'],
    ['dory.mongodb-studio', 'mongodb-studio'],
    ['dory.databend-studio', 'databend-driver'],
]);
for (const app of catalog.apps) {
    const target = [app.id, app.platform, app.arch].join('/');
    assert(!targets.has(target));
    targets.add(target);
    const repo = repositories.get(app.id);
    assert(repo && ['dorylab', 'dory'].includes(app.publisher));
    assert(app.url.startsWith('https://github.com/dorylab/' + repo + '/releases/download/'));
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
for (const id of repositories.keys()) {
    for (const platform of ['darwin/arm64', 'linux/x64', 'linux/arm64']) assert(targets.has(id + '/' + platform));
}
