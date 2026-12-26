import { createPrivateKey, sign, verify } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';

const key = createPrivateKey(process.env.CATALOG_SIGNING_KEY);
const publicKey = readFileSync('catalog-v4-public.pem');
if (key.asymmetricKeyType !== 'ed25519') throw Error('Unexpected signing key type');
for (const name of ['catalog-v5', 'catalog-media-v5']) {
    const file = 'out/' + name + '.json';
    const data = readFileSync(file);
    const signature = sign(null, data, key);
    if (!verify(null, data, publicKey, signature)) throw Error('Signing key mismatch');
    writeFileSync(file + '.sig', signature.toString('base64') + '\n');
}
