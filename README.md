# Dory Apps

[Browse downloads](https://github.com/dorylab/dory-apps/releases/latest) · [Build an App](https://getdory.dev/docs/apps) · [Dory Desktop](https://github.com/dorylab/dory/releases/latest)

Install apps through **App Center** in Dory 0.40.0 or later. Desktop supports Apple silicon. Self-hosted Linux x64 and arm64 deployments require [App Center configuration](https://github.com/dorylab/dory/blob/main/docs/apps/README.md). Headless does not run apps.

| App | Version | What it does |
| --- | --- | --- |
| Discover | 0.3.0 | Explore logs and events on ClickHouse, Apache Doris, DuckDB or StarRocks. |
| LanceDB Studio | 1.0.0 | Inspect local LanceDB tables, images, similar records and history. Includes a native driver. |

## Developer Kit

Use Node.js 24 and npm. Run the following in a fresh directory.

```sh
npx @getdory/create-app@1.0.0 my-events --template event-explorer --backend typescript --yes
cd my-events
npm run preview
```

The [portable kit](https://github.com/dorylab/dory-apps/releases/download/catalog-1/Dory-App-Kit-1.0.0.zip) includes six npm packages, localized documentation and the [Agent Skill](https://github.com/dorylab/skills). Third-party dependencies can require an internet connection.

## Release verification

Dory verifies the exact bytes of the schema 2 catalog and its media with independent Ed25519 signatures. The public key in this repository is for comparison with a trusted Dory build. Distribution assets and SHA-256 digests are published with each revision. Keep the trusted key separate from downloaded files.

- [Signed catalog](https://github.com/dorylab/dory-apps/releases/latest/download/catalog.json) and [signature](https://github.com/dorylab/dory-apps/releases/latest/download/catalog.json.sig)
- [Media](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-media.json) and [signature](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-media.json.sig)
