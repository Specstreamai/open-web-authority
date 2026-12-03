"""Write the open release (top N commercial domains) from domain_intel.parquet.

    uv run --no-project --with duckdb python make_open_authority_sample.py domain_intel.parquet out/ 100000

domain_intel.parquet already holds commercial domains only. Before release, each domain is also checked
against SpecStream's opt out list (hashes, not published), and listed domains are removed.
"""
import sys
from pathlib import Path

import duckdb

src, out = Path(sys.argv[1]), Path(sys.argv[2])
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 100000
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
    limit {limit}
"""
con.sql(f"copy ({q}) to '{out / 'data.parquet'}' (format parquet, compression zstd)")
con.sql(f"copy ({q}) to '{out / 'data.csv'}' (header, delimiter ',')")
