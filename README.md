# SpecStream Open Web Authority 10K

[![SpecStream Authority](https://api.specstream.ai/v1/badge/authority?domain=specstream.ai)](https://specstream.ai/tools/backlink-checker?domain=specstream.ai)

Add a live DA badge to your README with one line, here for stripe.com: [![SpecStream Authority](https://api.specstream.ai/v1/badge/authority?domain=stripe.com)](https://specstream.ai/tools/backlink-checker?domain=stripe.com)

```markdown
[![SpecStream Authority](https://api.specstream.ai/v1/badge/authority?domain=stripe.com)](https://specstream.ai/tools/backlink-checker?domain=stripe.com)
```

The 10,000 most linked commercial domains on the web, ranked by the link graph of SpecStream's own index of 6.77 billion pages, with the server platform each site answers from and the country it is tied to.

Built by [SpecStream](https://specstream.ai), the live web data engine. Released December 2026.

## What is in it

One row per domain. 10,000 rows. Two files with the same content: `data.parquet` (zstd) and `data.csv`.

| Column | Type | What it holds |
|---|---|---|
| `domain` | string | Registered domain, lower case, no scheme (`stripe.com`) |
| `authority_rank` | int | Position by link authority among commercial domains, 1 is the most linked |
| `authority_score` | int | Raw link authority on a 0 to 65535 scale, from the index's outbound link graph |
| `authority_0_100` | float | `authority_score / 655.35`, one decimal, for charts and thresholds |
| `server_platform` | string or null | The platform token the site's web server reports (`cloudflare`, `nginx`, `apache`, `microsoft-iis`, `amazon-s3`, `google`) |
| `country` | string or null | ISO 3166 alpha 2 country tied to the domain in the index |
| `org_count` | int | Organization entities the index read on the domain's pages |
| `product_count` | int | Product entities the index read on the domain's pages |
| `job_count` | int | Job posting entities the index read on the domain's pages |

Coverage in this release: `server_platform` on 9,366 of 10,000 rows, `country` on 3,327.

Largest groups: by country, US 1,437, DE 256, GB 192, FR 148, ES 135, CA 110. By server platform, Cloudflare 3,069, nginx 2,261, Apache 1,782, Microsoft IIS 225, Amazon S3 197, Google 192.

## How it was made

1. **Link authority.** The score comes from the outbound link graph of SpecStream's own web index (6.77 billion pages on December 2, 2026), scaled to 0 to 65535; the rank orders domains by it.
2. **Commercial only.** Government, military, education and intergovernmental domains are removed, with their second levels (`gov`, `mil`, `edu`, `int`, `gov.uk`, `ac.uk`, `gouv.fr`, `edu.au`, `k12.ca.us` and the like). Domains on SpecStream's opt out list are removed.
3. **Facts per domain.** `server_platform`, `country` and the entity counts come from the same index's host, fact and item count tables, joined to each domain in one streamed pass.
4. **This sample.** The top 10,000 rows by `authority_rank` from the full table. The contact column of the full table (generic role addresses such as `sales@`) is left out of the open release.

The script that builds the sample from the full table is below and in this repository as `make_open_authority_sample.py`.

```python
"""Write the 10,000 domain open sample from domain_intel.parquet.

    uv run --no-project --with duckdb python make_open_authority_sample.py domain_intel.parquet out/
"""
import sys
from pathlib import Path

import duckdb

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
con = duckdb.connect()
q = f"""
    select domain, authority_rank, authority_score,
           round(authority_score / 655.35, 1) as authority_0_100,
           nullif(server_platform, '') as server_platform,
           nullif(country, '') as country,
           org_count, product_count, job_count
    from read_parquet('{src}')
    where domain is not null
    order by authority_rank
    limit 10000
"""
con.sql(f"copy ({q}) to '{out / 'data.parquet'}' (format parquet, compression zstd)")
con.sql(f"copy ({q}) to '{out / 'data.csv'}' (header, delimiter ',')")
```

## Use it

```python
from datasets import load_dataset

ds = load_dataset("SpecStreamAI/open-web-authority-10k", split="train")
top_cloudflare = ds.filter(lambda r: r["server_platform"] == "cloudflare")
print(len(top_cloudflare))
```

```python
import duckdb
duckdb.sql("""
    select country, count(*) as domains, round(avg(authority_0_100), 1) as avg_authority
    from 'hf://datasets/SpecStreamAI/open-web-authority-10k/data.parquet'
    where country is not null
    group by 1 order by 2 desc limit 10
""").show()
```

Good uses: a prior for ranking or filtering web search results, seed lists for crawlers, market maps of web infrastructure (which CDNs and servers the most linked sites run on), and features for models that judge source quality.

## Limits of this release

`server_platform` is the token a server sends, so a site behind a CDN shows the CDN. `country` is filled where the index holds a clear tie and is empty otherwise. Authority measures links in SpecStream's index, so it reflects that index's crawl, and it is not a traffic figure.

## The full data

This sample is the top of a much larger table. For any single company domain, one call returns its AI vendors, sub processor count, trust center, cloud vendors, a sanctions screen and its newest SEC Form D filing:

```bash
curl -X POST https://api.specstream.ai/v1/x402/enrich-company \
  -H "Content-Type: application/json" \
  -d '{"domain": "notion.com"}'
```

$0.05 a domain, paid per call with x402, no key needed. Which companies use a given vendor (`/v1/x402/companies-using`), and any list described in plain words with a source URL on every value (Deep Search), are on the same API. Docs: https://specstream.ai/agents.md

To rank, filter or enrich live web results with the same index, the [SpecStream Search API](https://specstream.ai/search-api) answers at $1 per 1,000 searches on the fast tier.

## Free tools and the MCP server

In the browser, no signup:

* [Domain profile, stripe.com](https://specstream.ai/data/domain/stripe.com): the public page for one domain, with its authority, referring domains, rank and top backlinks.
* [Backlink checker](https://specstream.ai/tools/backlink-checker): authority, rank, referring domains and anchors for any domain.
* [DORA subprocessor check](https://specstream.ai/tools/dora-subprocessor-check): a SaaS vendor's subprocessors with their LEIs, as Register of Information rows.
* [Google CSE migrator](https://specstream.ai/tools/google-cse-migrator): run a Custom Search query on the drop in endpoint in the browser.
* [Token tax calculator](https://specstream.ai/tools/token-tax-calculator): how many tokens a search reply puts in front of your model, and what that costs. Measured script and results: [web-search-api-benchmarks/token-tax](https://github.com/Specstreamai/web-search-api-benchmarks/tree/main/token-tax).

For agents:

* MCP server: `https://api.specstream.ai/mcp` (Streamable HTTP, Bearer key or OAuth) gives an agent the same calls. Setup for each client: [specstream.ai/docs/mcp](https://specstream.ai/docs/mcp).

## License and citation

Released under CC BY 4.0. Credit "SpecStream Open Web Authority 10K, SpecStream SAS, December 2026" with a link to https://specstream.ai.

```bibtex
@dataset{specstream_open_web_authority_10k_2026,
  title     = {SpecStream Open Web Authority 10K},
  author    = {{SpecStream SAS}},
  year      = {2026},
  month     = {12},
  url       = {https://huggingface.co/datasets/SpecStreamAI/open-web-authority-10k},
  publisher = {Hugging Face}
}
```

To have a domain removed from future releases, write to support@specstream.ai.

## Other copies

The same two files are on Kaggle as [specstream/open-web-authority-10k](https://www.kaggle.com/datasets/specstream/open-web-authority-10k), and on GitHub as [Specstreamai/open-web-authority-10k](https://github.com/Specstreamai/open-web-authority-10k).
