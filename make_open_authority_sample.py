"""Write the 10,000 domain open sample from domain_intel.parquet for Hugging Face and Kaggle.

    uv run --no-project --with duckdb python -I var/conquest/tools/make_open_authority_sample.py \
        var/conquest/domain_intel.parquet var/conquest/open_authority_sample

Keeps the top 10,000 commercial domains by authority_rank. Drops generic_role_email: a public sample carries no
addresses. Adds authority_0_100 (authority_score / 655.35, one decimal) beside the raw 0..65535 score.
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
n, platforms, countries = con.sql(
    f"select count(*), count(server_platform), count(country) from read_parquet('{out / 'data.parquet'}')").fetchall()[0]
print(f"rows {n}; with server_platform {platforms}; with country {countries}")
print(con.sql(f"select country, count(*) c from read_parquet('{out / 'data.parquet'}') where country is not null group by 1 order by c desc limit 8"))
print(con.sql(f"select server_platform, count(*) c from read_parquet('{out / 'data.parquet'}') where server_platform is not null group by 1 order by c desc limit 8"))
