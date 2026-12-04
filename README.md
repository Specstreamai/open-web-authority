# SpecStream Open Web Authority 100K

[![SpecStream Authority](https://api.specstream.ai/v1/badge/authority?domain=specstream.ai)](https://specstream.ai/tools/backlink-checker?domain=specstream.ai)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24798026.svg)](https://doi.org/10.5281/zenodo.24798026)

The 100,000 most linked commercial domains on the web, ranked by the link graph of SpecStream's own web index, which scores 223.9 million domains. Each row carries the authority score, its rank, the server platform the site answers from and the country tied to it. CC BY 4.0.

Built by [SpecStream](https://specstream.ai), the live web data engine. Released December 3, 2026. This release replaces the 10K release of December 2: its first 10,000 rows are the 10K file, byte for byte.

## What is in it

One row per domain, 100,000 rows, in two files with the same content: `data.parquet` (zstd, 1.7 MB) and `data.csv` (4.7 MB).

| Column | Type | What it holds |
|---|---|---|
| `domain` | string | Registered domain, lower case, no scheme (`stripe.com`) |
| `authority_rank` | int | Position by link authority among all 223.9M scored domains, 1 is the most linked. Public bodies removed from this release keep their place in the count, so row 100,000 is rank 106,833 |
| `authority_score` | int | Raw link authority on a 0 to 65535 scale, from the index's outbound link graph |
| `authority_0_100` | float | `authority_score / 655.35`, one decimal, for charts and thresholds |
| `server_platform` | string or null | The platform token the site's web server reports (`cloudflare`, `nginx`, `apache`, `microsoft-iis`, `litespeed`, `vercel`) |
| `country` | string or null | ISO 3166 alpha 2 country tied to the domain in the index |
| `org_count` | int | Organization entities the index read on the domain's pages |
| `product_count` | int | Product entities the index read on the domain's pages |
| `job_count` | int | Job posting entities the index read on the domain's pages |

Coverage: `server_platform` on 88,944 rows, `country` on 16,324. Score at row 10,000: 51.5. Score at row 100,000: 39.8.

## What the 100K shows

| Server platform | Top 1,000 | Rows 1,001 to 10,000 | Rows 10,001 to 100,000 |
|---|---|---|---|
| Cloudflare | 31.5% | 32.9% | 27.2% |
| nginx | 24.1% | 24.1% | 24.3% |
| Apache | 14.1% | 19.6% | 25.8% |
| Microsoft IIS | under 2% | 2.5% | 4.1% |

Shares are of the rows where the server names a platform. Apache nearly doubles its share from the top 1,000 to the long tail, while Cloudflare peaks among the next 9,000.

Largest groups across all 100,000 rows. By server platform: Cloudflare 24,712, Apache 22,337, nginx 21,594, Microsoft IIS 3,525, LiteSpeed 2,523, OpenResty 1,422, Google 1,250, Amazon S3 1,211, Vercel 860, GitHub Pages 733. By country: US 5,807, DE 1,246, GB 964, FR 801, CA 571, ES 551. By top level domain: .com 42,428, .org 15,439, .net 3,832, .de 3,678, .jp 3,279. There are 278 `.ai` domains, led by muse.ai, meta.ai, beacons.ai and perplexity.ai.

## How it was made

1. **Link authority.** The score comes from the outbound link graph of SpecStream's own web index, scaled to 0 to 65535; the rank orders the 223.9M scored domains by it.
2. **Commercial only.** Government, military, education and intergovernmental domains are removed, with their second levels (`gov`, `mil`, `edu`, `int`, `gov.uk`, `ac.uk`, `gouv.fr`, `edu.au`, `k12.ca.us` and the like).
3. **Opt outs.** Every domain was checked on December 3, 2026 against SpecStream's opt out list, and listed domains are removed.
4. **Facts per domain.** `server_platform`, `country` and the entity counts come from the same index's host, fact and item count tables, joined to each domain in one streamed pass.
5. **This release.** The top 100,000 rows by `authority_rank`. Contact columns of the full table are left out of the open release.

`make_open_authority_sample.py` in this repository writes the release from the full table.

## Use it

```python
import duckdb

duckdb.sql("""
    select server_platform, count(*) as domains, round(avg(authority_0_100), 1) as avg_authority
    from 'https://raw.githubusercontent.com/Specstreamai/open-web-authority/main/data.parquet'
    where server_platform is not null
    group by 1 order by 2 desc limit 10
""").show()
```

```python
import pandas as pd

df = pd.read_parquet("data.parquet")
fintech = df[df.domain.str.contains("pay|bank|card")].head(20)
print(fintech[["domain", "authority_rank", "authority_0_100", "server_platform"]])
```

Good uses: a prior for ranking or filtering web search results, seed lists for crawlers, market maps of web infrastructure, and features for models that judge source quality.

## Any domain past row 100,000, live

The file stops at 100,000. The live index answers for all 223.9M domains, with referring domains, backlinks and anchor texts that this file does not carry.

```bash
curl "https://api.specstream.ai/v1/authority?domains=stripe.com,notion.com" \
  -H "Authorization: Bearer $SPECSTREAM_API_KEY"
```

* [Backlinks API](https://specstream.ai/backlinks-api): authority, rank and referring domains at $0.50 per 1,000 calls of up to 10 domains; backlinks at $4 per 1,000 calls; anchor texts at $3 per 1,000 calls.
* [Free backlink checker](https://specstream.ai/tools/backlink-checker): the same numbers for any domain in the browser.
* [Domain page, stripe.com](https://specstream.ai/data/domain/stripe.com): one public page per domain with its top backlinks.
* Live badge for any README, free and with no key. For your own domain:

```markdown
[![SpecStream Authority](https://api.specstream.ai/v1/badge/authority?domain=stripe.com)](https://specstream.ai/tools/backlink-checker?domain=stripe.com)
```

Every new account gets $2 of credit with no card. Teams that run the API every day take the [$49 a month Starter plan](https://specstream.ai/pricing), and a $1,000 prepay buys $1,200 of credit.

## More from the same engine

* [Search API](https://specstream.ai/search-api): live web search at $1 per 1,000 calls on the fast tier, first on WideSearch and 99 on SimpleQA Verified ([method and scores](https://specstream.ai/benchmarks)).
* [Google CSE migrator](https://specstream.ai/tools/google-cse-migrator): Google's Custom Search JSON API ends on January 1, 2027; the drop in `/customsearch/v1` route keeps your code and your JSON.
* [DORA API](https://specstream.ai/dora-api) and the [free DORA subprocessor check](https://specstream.ai/tools/dora-subprocessor-check): a SaaS vendor's subprocessors with GLEIF LEIs as Register of Information rows.
* [Web search API benchmarks](https://github.com/Specstreamai/web-search-api-benchmarks): reproducible cost, latency and token tax harness.
* MCP server: `https://api.specstream.ai/mcp`, setup at [specstream.ai/docs/mcp](https://specstream.ai/docs/mcp).

## Related data and plans

* Link graph on the same key: [Backlinks API](https://specstream.ai/backlinks-api)
* Open samples with DOIs: [Open Web Authority 100K](https://zenodo.org/records/24798026) and [Open Web Authority 10K](https://zenodo.org/records/24770306)
* API reference, quickstarts and the MCP server: [specstream.ai/docs](https://specstream.ai/docs)
* Every request ready to run in Postman: [SpecStream API collection](https://www.postman.com/specstream-9463290/specstream/collection/b1o0cmn/specstream-api)
* Ready datasets searched in plain words: [dataset finder](https://specstream.ai/tools/dataset-finder)
* Current offers: [specstream.ai/deals](https://specstream.ai/deals)
* Monthly plans: Starter $49, Growth $199 and Scale $499, each fee paid back as API credit; Enterprise from $2,500 a month. Every new account starts with $2 of credit, no card: [specstream.ai/pricing](https://specstream.ai/pricing)

## License and citation

CC BY 4.0. Credit "SpecStream Open Web Authority 100K, SpecStream SAS, December 2026" with a link to https://specstream.ai.

```bibtex
@dataset{specstream_open_web_authority_100k_2026,
  title     = {SpecStream Open Web Authority 100K},
  author    = {{SpecStream SAS}},
  year      = {2026},
  month     = {12},
  version   = {1.0.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24798026},
  url       = {https://doi.org/10.5281/zenodo.24798026}
}
```

To have a domain removed from future releases, write to support@specstream.ai.

## Other copies

* Zenodo, with its DOI: [10.5281/zenodo.24798026](https://doi.org/10.5281/zenodo.24798026)
* Kaggle: [specstream/open-web-authority-100k](https://www.kaggle.com/datasets/specstream/open-web-authority-100k)
* Hugging Face: [SpecStreamAI/open-web-authority](https://huggingface.co/datasets/SpecStreamAI/open-web-authority)
* The 10K release of December 2: [Kaggle](https://www.kaggle.com/datasets/specstream/open-web-authority-10k) and [Hugging Face](https://huggingface.co/datasets/SpecStreamAI/open-web-authority-10k)
