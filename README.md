# Dory Apps

[Browse downloads](https://github.com/dorylab/dory-apps/releases/latest) · [Build an App](https://getdory.dev/docs/apps) · [Dory Desktop](https://github.com/dorylab/dory/releases/latest)

Install apps through **App Center** in Dory 0.40.0 or later. Desktop supports Apple silicon. Self-hosted Linux x64 and arm64 deployments require [App Center configuration](https://github.com/dorylab/dory/blob/main/docs/apps/README.md). Headless does not run apps.

| App | Version | What it does |
| --- | --- | --- |
| Log Viewer | [0.4.1](https://github.com/dorylab/dory-apps/releases/tag/catalog-4) | Explore logs, filter by severity and compare events on ClickHouse, Apache Doris, DuckDB or StarRocks. |
| LanceDB Studio | [1.3.0](https://github.com/dorylab/lancedb-studio/releases/tag/v1.3.0) | Compare vector retrieval, visualize embeddings and run read-only SQL over pinned snapshots. Includes a native driver. |
| Elasticsearch Studio | [0.4.0](https://github.com/dorylab/elasticsearch-studio/releases/tag/v0.4.0) | Explore logs, compare search rankings and inspect cluster health. |
| MongoDB Studio | [0.4.0](https://github.com/dorylab/mongodb-studio/releases/tag/v0.4.0) | Browse documents, preview pipelines and review query plans. |
| Databend Studio | [0.3.4](https://github.com/dorylab/databend-driver/releases/tag/v0.3.4) | Import Stage files, compare snapshot rows and restore historical data over Dory-managed SSH and TLS connections. |

Databend Studio 0.3.4 requires Dory 0.42.2 or later. See the [Studio guide](https://github.com/dorylab/databend-driver/blob/v0.3.4/studio/README.md) for access requirements and row comparison limits.

LanceDB Studio 1.3.0, Elasticsearch Studio 0.4.0 and MongoDB Studio 0.4.0 use standard record operations and require a host with the v6 App Center catalog. Hosts on v5 retain LanceDB Studio 1.2.0, Elasticsearch Studio 0.3.0 and MongoDB Studio 0.3.1. Work can read approved connections and request single-record inserts, updates and deletes. Review changes in **Ask before writing** mode. LanceDB writes require a local table and the current table version. Object storage and snapshot SQL stay read-only.

Dory 0.43.0 and other v4 clients retain LanceDB Studio 1.1.1, Elasticsearch Studio 0.2.1 and MongoDB Studio 0.2.1. Dory 0.41.1 continues to use v2.

**Discover is now Log Viewer.** Select **Update** on your existing installation in App Center to keep your configured views, filters, history and table layout. All catalog channels carry the same Log Viewer packages. [Watch the sample walkthrough](https://github.com/dorylab/dory-apps/releases/download/catalog-4/log-viewer.webm).

LanceDB Studio 1.2.0 opens pinned table versions in the native Dory SQL Console. The v2 catalog retains LanceDB Studio 1.1.1 and the original catalog retains 1.0.0. Updating the host does not change existing connections. See the [Studio guide](https://github.com/dorylab/lancedb-studio/blob/v1.2.0/README.md) for the offline demo and optional model permissions.

## Developer Kit

Use Node.js 24 and npm. Run the following in a fresh directory.

```sh
npx @getdory/create-app@1.0.0 my-events --template event-explorer --backend typescript --yes
cd my-events
npm run preview
```

The [portable kit](https://github.com/dorylab/dory-apps/releases/download/catalog-1/Dory-App-Kit-1.0.0.zip) includes six npm packages, localized documentation and the [Agent Skill](https://github.com/dorylab/skills). Third-party dependencies can require an internet connection.

## Release verification

- [Current catalog](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-v6.json) and [media](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-media-v6.json) use the v4 public key.
- [v5 catalog](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-v5.json) and [media](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-media-v5.json) use the v4 public key.
- [Previous catalog](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-v4.json) and [media](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-media-v4.json) use the v4 public key.

Dory verifies the exact bytes of the schema 2 catalog and its media with independent Ed25519 signatures. The public key in this repository is for comparison with a trusted Dory build. Distribution assets and SHA-256 digests are published with each revision. Keep the trusted key separate from downloaded files.

- [Signed catalog](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-v2.json) and [signature](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-v2.json.sig)
- [Media](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-media-v2.json) and [signature](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-media-v2.json.sig)
- [Legacy catalog](https://github.com/dorylab/dory-apps/releases/latest/download/catalog.json) and [legacy media](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-media.json) include Log Viewer 0.4.1 alongside Studio 1.0.0 in revision 4.

## Automated releases

The v6, v5 and v4 channels use [the same public key](catalog-v4-public.pem). The earlier channels retain the original key. The release SHA256SUMS asset covers every file except itself. The root SHA256SUMS is the revision 5 baseline.

For Elasticsearch Studio, MongoDB Studio and LanceDB Studio, bump the package and manifest versions on main, then run **Verify and package** on main with **publish** enabled. The catalog checks every 30 minutes or on manual dispatch. Updates require all three GitHub-hosted build attestations from the pinned release commit on main and the same reviewed manifest except for the version. The sync job cannot read the signing secret. For manifest changes, review the new permissions and update the pinned manifest before resuming.

For a reviewed update, edit `catalog/catalog-v6.json` and `catalog/catalog-media-v6.json`, increment their shared revision by one, and update notes.md. A push to main changing these JSON files triggers Publish App Center. It verifies all archives, preserves all signed channels from revision 10, signs both v6 documents through the main-only catalog-signing environment, compares uploaded digests and publishes the draft. Use workflow_dispatch on main to retry. Never put signing credentials in PRs, artifacts or logs.
