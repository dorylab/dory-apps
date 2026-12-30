# Dory Apps

[Browse downloads](https://github.com/dorylab/dory-apps/releases/latest) · [Build an App](https://getdory.dev/docs/apps) · [Dory Desktop](https://github.com/dorylab/dory/releases/latest)

Install apps through **App Center** in Dory 0.40.0 or later. Desktop supports Apple silicon. Self-hosted Linux x64 and arm64 deployments require [App Center configuration](https://github.com/dorylab/dory/blob/main/docs/apps/README.md). Headless does not run apps.

| App | Version | What it does |
| --- | --- | --- |
| Log Viewer | [0.4.1](https://github.com/dorylab/dory-apps/releases/tag/catalog-4) | Explore logs, filter by severity and compare events on ClickHouse, Apache Doris, DuckDB or StarRocks. |
| LanceDB Studio | [Latest release](https://github.com/dorylab/lancedb-studio/releases/latest) | Compare vector retrieval, visualize embeddings and run read-only SQL over pinned snapshots. Includes a native driver. |
| Elasticsearch Studio | [Latest release](https://github.com/dorylab/elasticsearch-studio/releases/latest) | Explore logs, compare search rankings and inspect cluster health. |
| MongoDB Studio | [Latest release](https://github.com/dorylab/mongodb-studio/releases/latest) | Browse documents, preview pipelines and review query plans. |
| Databend Studio | [0.4.0](https://github.com/dorylab/databend-driver/releases/tag/v0.4.0) | Import Stage files, compare snapshot rows and restore historical data over Dory-managed SSH and TLS connections. |
| Web Data | [0.5.1](https://github.com/dorylab/web-data/releases/tag/v0.5.1) | Collect web data and analyze saved snapshots on Apple silicon Macs. |

Use [Dory 0.45.1 or later](https://github.com/dorylab/dory/releases/tag/v0.45.1) with these data sources. Work can reuse a query result in Chart and Report. Snapshots stay fixed until you refresh an eligible read. Knowledge can flag field changes and prepare a Markdown preview. You choose when to save it.

For Web Data, create a new connection and select the existing snapshot folder if you previously used the local OpenCLI build. Refresh reads saved data. Run collection in the workspace to retrieve new data from a website.

Databend Studio supports Apple silicon Macs and self-hosted Linux x64 and arm64. See the [Studio guide](https://github.com/dorylab/databend-driver/blob/v0.4.0/studio/README.md) for access requirements and row comparison limits.

Starting with LanceDB Studio 1.3.0, Elasticsearch Studio 0.4.0 and MongoDB Studio 0.4.0, these apps use standard record operations and require a host with the v6 App Center catalog. Hosts on v5 retain LanceDB Studio 1.2.0, Elasticsearch Studio 0.3.0 and MongoDB Studio 0.3.1. Work can read approved connections and request single-record inserts, updates and deletes. Review changes in **Ask before writing** mode. LanceDB writes require a local table and the current table version. Object storage and snapshot SQL stay read-only.

Dory 0.43.0 and other v4 clients retain LanceDB Studio 1.1.1, Elasticsearch Studio 0.2.1 and MongoDB Studio 0.2.1. Dory 0.41.1 continues to use v2.

**Discover is now Log Viewer.** Select **Update** on your existing installation in App Center to keep your configured views, filters, history and table layout. All catalog channels carry the same Log Viewer packages. [Watch the sample walkthrough](https://github.com/dorylab/dory-apps/releases/download/catalog-4/log-viewer.webm).

LanceDB Studio 1.2.0 opens pinned table versions in the native Dory SQL Console. The v2 catalog retains LanceDB Studio 1.1.1 and the original catalog retains 1.0.0. Updating the host does not change existing connections. See the [Studio guide](https://github.com/dorylab/lancedb-studio/blob/v1.2.0/README.md) for the offline demo and optional model permissions.

## Redis Studio

[Redis Studio 0.3.2](https://github.com/dorylab/redis-studio/releases/tag/v0.3.2) is available in App Center on Apple silicon Macs and self-hosted Linux x64 and arm64 servers. Upgrade to [Dory 0.47.0](https://github.com/dorylab/dory/releases/tag/v0.47.0) or later before updating the plugin. This update adds the Redis logo to Data Sources and the connection switcher. Existing connections keep their settings.

Browse seven data types on standalone, Sentinel or Cluster connections. All matches respects the key pattern and type filter. Review each batch before deleting keys or changing expiry. The key list and open details refresh after each batch. Writes require Redis 7 or newer and appropriate permissions. See the [connection and batch guide](https://github.com/dorylab/redis-studio/blob/v0.3.2/README.md) for RedisJSON support, large keys and access controls.

## Read-only Studio apps

These data sources require Dory host capability level **0.46.0** or later. They are available in the signed v6 catalog for Apple silicon Macs and self-hosted Linux x64 and ARM64 servers. Dory 0.45.1 cannot install them. For the SQL apps, see [supported read-only queries](https://github.com/dorylab/dory/blob/main/docs/apps/remote-sql.md#read-only-analytics-for-independent-drivers).

| App | Version | Connection |
| --- | --- | --- |
| [libSQL Studio](https://github.com/dorylab/libsql-studio) | [0.1.0](https://github.com/dorylab/libsql-studio/releases/tag/v0.1.0) | Remote libSQL over HTTP or HTTPS. Use HTTPS with a token. |
| [Turso Studio](https://github.com/dorylab/turso-studio) | [0.1.0](https://github.com/dorylab/turso-studio/releases/tag/v0.1.0) | Turso database HTTPS endpoint and API token. |
| [TiDB Studio](https://github.com/dorylab/tidb-studio) | [0.1.0](https://github.com/dorylab/tidb-studio/releases/tag/v0.1.0) | TiDB over the MySQL protocol. |
| [OceanBase Studio](https://github.com/dorylab/oceanbase-studio) | [0.1.0](https://github.com/dorylab/oceanbase-studio/releases/tag/v0.1.0) | OceanBase in MySQL mode. |
| [CockroachDB Studio](https://github.com/dorylab/cockroachdb-studio) | [0.1.0](https://github.com/dorylab/cockroachdb-studio/releases/tag/v0.1.0) | CockroachDB over the PostgreSQL protocol. |
| [PGlite Studio](https://github.com/dorylab/pglite-studio) | [0.1.0](https://github.com/dorylab/pglite-studio/releases/tag/v0.1.0) | A standalone PGlite Socket service. |
| [Trino Studio](https://github.com/dorylab/trino-studio) | [0.1.0](https://github.com/dorylab/trino-studio/releases/tag/v0.1.0) | Trino coordinator with catalog and schema selection. |
| [Presto Studio](https://github.com/dorylab/presto-studio) | [0.1.0](https://github.com/dorylab/presto-studio/releases/tag/v0.1.0) | Presto coordinator with catalog and schema selection. |

## Developer Kit

Download the [portable App Kit 1.2.0](https://github.com/dorylab/dory-apps/releases/download/app-kit-v1.2.0/Dory-App-Kit-1.2.0.zip). It includes six npm packages, localized documentation and the [Agent Skill](https://github.com/dorylab/skills). With Node.js 24 and npm, run the following from a fresh directory. Third-party dependencies may require an internet connection.

```sh
node /path/to/kit/create.mjs my-db --template remote-driver --yes
cd my-db
npm test
npm run check
```

You can also run `npx @getdory/create-app@1.2.0 my-db --template remote-driver --yes` with npm instead of downloading the ZIP.

Choose `directory-driver` for a local directory. Both templates use Dory Explorer on hosts 0.44.0 or later. Edit the database operations in `driver/src/index.ts`.

Use the `orders-example` template with Dory 0.45.1 or newer to try source aggregation, pagination, chart and report snapshots, and Knowledge metadata. See the [Work guide](https://github.com/dorylab/dory/blob/v0.45.1/docs/apps/work.md).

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

### Publish a data source

1. Use a public GitHub repository with a `main` branch. Set permanent app, publisher and driver IDs in `dory.manifest.json` and a description in `package.json`. Replace the local placeholders, synchronize both versions, and commit the lockfiles. Only include PNGs intended for publication in `docs/`.
2. On `main`, run **Verify and package** with **publish** enabled. The template tests, packages and attests builds for Apple silicon, Linux x64 and Linux arm64, then creates the versioned GitHub release. Regular pushes and pull requests only test and package.
3. For the first release, copy the generated `<app-id>.registration.json` and `<app-id>.manifest.json` release assets into `catalog/requests/` in a pull request here. Propose only those files. Applications from other GitHub organizations follow the same process. These requests have no effect on automatic sync.
4. After approval, bump both versions and publish another release from the same workflow. App Center checks every 30 minutes. Changes to the repository, release workflow, manifest (including permissions, capabilities and minimum host) or backend contract require a new review. Resubmit both files with a new version to update the listing or its screenshot names.

### Review a request

Reviewers check the publisher, release commit, workflow and build scripts, connection fields, permissions, driver methods, backend and media. Check the request against the public release, review the source and confirm ownership independently. Provenance proves where a build came from. The reviewer decides whether the repository and code can be trusted for future versions.

Merge only the two request files. From a trusted, updated checkout of `dorylab/dory-apps` on `main`, run the review command and inspect its output. Supply the exact token it prints to **Publish App Center** on `main` after approval.

```sh
python3 catalog/review.py example.orders
gh workflow run catalog.yml --ref main -f review='example.orders@<fingerprint>'
```

The token binds both files and is public. Authorization comes from the official repository's workflow dispatch and main-branch write permissions. Treat changes to the workflow, scripts, [approved registry](catalog/registry.json), pinned manifests and catalog as privileged release changes. Never merge such changes as part of a registration request. Protect those permissions and never run submitted code with release credentials.

The catalog requires Apple silicon, Linux x64 and Linux arm64 archives for each app. Web Data (`dory.web-data`, driver `web-data`) from `dorylab/web-data` supports Apple silicon only. Its single archive must pass the same provenance and metadata checks. Registration requests cannot select platforms.

The sync job checks each required package against GitHub-hosted provenance for the specified commit on `main`, the reviewed workflow hash, manifest, publisher, backend contract and target platform. It records the approval and updates the v6 catalog only after verification. A failed verification leaves the published version available. A separate job signs the catalog and media through the main-only `catalog-signing` environment, compares uploaded digests, and publishes a draft. The sync job and plugin repositories never receive the catalog signing key.

### Maintain the catalog

For a manually managed app, edit `catalog/catalog-v6.json` and `catalog/catalog-media-v6.json`, increment their shared revision by one, and update `catalog/notes.md`. A push to main changing these JSON files triggers **Publish App Center**. It verifies all archives and preserves all signed channels from revision 10. Retry interrupted publications with workflow dispatch on main. Use `--latest=false` for standalone App Kit releases so the latest release URL always serves the catalog.
