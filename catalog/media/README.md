# App Center media

The App Center gallery uses 1500 × 960 screenshots taken in Dory Desktop’s Explorer and SQL Console with an isolated workspace. Each preview uses the published plugin manifest and a test bridge with sample data. SQL result sets were calculated from those samples in SQLite. Redis shows the key preview and schema. These screenshots illustrate the UI and do not certify connectivity to a live database.

Keep each driver's icon and gallery in its own folder. Use the catalog release tag for screenshot URLs so that a future edit cannot change a published preview. Set the first image as the single preview in the main catalog as well. When a new package has its own icon or registered screenshots, those take precedence over the corresponding catalog assets.

## Icon sources

Each PNG is a 256 × 256 transparent rasterization of the brand mark. Names and marks belong to their respective owners.

| Plugin | Source |
|---|---|
| Redis Studio | [TheSVG](https://thesvg.org/icons/redis/default.svg) |
| PGlite Studio | [PGlite](https://pglite.dev/img/brand/icon-light.svg) |
| CockroachDB Studio | [TheSVG](https://thesvg.org/icons/cockroachdb/default.svg) |
| Presto Studio | [TheSVG](https://thesvg.org/icons/presto/default.svg) · [PrestoDB reference](https://github.com/prestodb/presto/blob/414ab2a6bbdcca6479c2615b048920adac34dd20/presto-docs/src/main/resources/logo/web/fb/dark-blue/Presto_FB_Lockups_DARKBLUE_BG-14.svg) |
| Turso Studio | [TheSVG](https://thesvg.org/icons/turso/default.svg) |
| libSQL Studio | [Feather SVG in Raycast extensions](https://github.com/raycast/extensions/blob/3bf1838573f1d6cc20ce5fcfdb354df0a97dc1c2/extensions/dokploy/assets/libsql.svg) · [Official libSQL reference](https://github.com/tursodatabase/libsql/assets/950181/6c8679e7-65a9-4777-b08a-2ddf4321160f) |
| Trino Studio | [TheSVG](https://thesvg.org/icons/trino/default.svg) |
| OceanBase Studio | [TheSVG](https://thesvg.org/icons/oceanbase/default.svg) · Only the symbol is used in the PNG. |
| TiDB Studio | [TheSVG](https://thesvg.org/icons/tidb/default.svg) |

The [TheSVG registry](https://thesvg.org/api/registry.json) did not list PGlite or libSQL at the time of retrieval.
