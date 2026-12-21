# Dory Apps

[Browse downloads](https://github.com/dorylab/dory-apps/releases/latest) · [Build an App](https://getdory.dev/docs/apps) · [Dory Desktop](https://github.com/dorylab/dory/releases/latest)

Install apps through **App Center** in Dory 0.40.0 or later. Desktop supports Apple silicon. Self-hosted Linux x64 and arm64 deployments require [App Center configuration](https://github.com/dorylab/dory/blob/main/docs/apps/README.md). Headless does not run apps.

| App | Version | What it does |
| --- | --- | --- |
| Log Viewer | [0.4.1](https://github.com/dorylab/dory-apps/releases/tag/catalog-4) | Explore logs, filter by severity and compare events on ClickHouse, Apache Doris, DuckDB or StarRocks. |
| LanceDB Studio | [1.1.1](https://github.com/dorylab/lancedb-studio/releases/tag/v1.1.1) | Compare vector retrieval, visualize embeddings and run read-only SQL over pinned snapshots. Includes a native driver. |
| Elasticsearch Studio | [0.2.1](https://github.com/dorylab/elasticsearch-studio/releases/tag/v0.2.1) | Explore logs, compare search rankings and inspect cluster health. |
| MongoDB Studio | [0.2.1](https://github.com/dorylab/mongodb-studio/releases/tag/v0.2.1) | Browse documents, preview pipelines and review query plans. |
| Databend Studio | [0.3.4](https://github.com/dorylab/databend-driver/releases/tag/v0.3.4) | Import Stage files, compare snapshot rows and restore historical data over Dory-managed SSH and TLS connections. |

Databend Studio 0.3.4 requires Dory 0.42.2 or later. See the [Studio guide](https://github.com/dorylab/databend-driver/blob/v0.3.4/studio/README.md) for access requirements and row comparison limits.

Elasticsearch Studio and MongoDB Studio require a v4-enabled host. Dory 0.41.1 continues to use v2.

**Discover is now Log Viewer.** Select **Update** on your existing installation in App Center to keep your configured views, filters, history and table layout. Both catalog channels carry the same Log Viewer packages. [Watch the sample walkthrough](https://github.com/dorylab/dory-apps/releases/download/catalog-4/log-viewer.webm).

Studio 1.1.1 updates the App Center gallery with English screenshots and requires a Dory build with the new catalog channel, snapshot SQL and retrieval APIs (minimum host level 0.40.1). Legacy builds continue to receive Studio 1.0.0. Updating the host does not change existing connections. See the [Studio guide](https://github.com/dorylab/lancedb-studio/blob/v1.1.1/README.md) for the offline demo and optional model permissions.

## Developer Kit

Use Node.js 24 and npm. Run the following in a fresh directory.

```sh
npx @getdory/create-app@1.0.0 my-events --template event-explorer --backend typescript --yes
cd my-events
npm run preview
```

The [portable kit](https://github.com/dorylab/dory-apps/releases/download/catalog-1/Dory-App-Kit-1.0.0.zip) includes six npm packages, localized documentation and the [Agent Skill](https://github.com/dorylab/skills). Third-party dependencies can require an internet connection.

## Release verification

- [Current catalog](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-v4.json) and [media](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-media-v4.json) use the v4 public key.

Dory verifies the exact bytes of the schema 2 catalog and its media with independent Ed25519 signatures. The public key in this repository is for comparison with a trusted Dory build. Distribution assets and SHA-256 digests are published with each revision. Keep the trusted key separate from downloaded files.

- [Signed catalog](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-v2.json) and [signature](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-v2.json.sig)
- [Media](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-media-v2.json) and [signature](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-media-v2.json.sig)
- [Legacy catalog](https://github.com/dorylab/dory-apps/releases/latest/download/catalog.json) and [legacy media](https://github.com/dorylab/dory-apps/releases/latest/download/catalog-media.json) include Log Viewer 0.4.1 alongside Studio 1.0.0 in revision 4.

## Automated releases

The v4 channel uses [the rotated public key](catalog-v4-public.pem). Old channels retain the original key. The release SHA256SUMS asset covers every file except itself. The root SHA256SUMS is the revision 5 baseline.

For Elasticsearch Studio and MongoDB Studio, bump the package and manifest versions on main, then run **Verify and package** on main with **publish** enabled. The catalog checks every 30 minutes or on manual dispatch. Updates require all three GitHub-hosted build attestations from the pinned release commit on main and the same reviewed manifest except for the version. The sync job cannot read the signing secret. For manifest changes, review the new permissions and update the pinned manifest before resuming.

For a reviewed update, edit both documents in catalog/, increment their shared revision by one, and update notes.md. A push to main changing these JSON files triggers Publish App Center. It verifies all archives, carries forward the original signed channels, signs both v4 documents through the main-only catalog-signing environment, compares uploaded digests and publishes the draft. Use workflow_dispatch on main to retry. Never put signing credentials in PRs, artifacts or logs.
