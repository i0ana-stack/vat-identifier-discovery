"""Sampling must be deterministic and independent of row order."""
import duckdb
import pandas as pd
from vatdisc import sample


def _toy_parquet(tmp_path, shuffle_seed):
    rows = []
    cats = ["NO ACCOUNTS FILED", "MICRO ENTITY", "SMALL", "FULL", "DORMANT"]
    for i in range(2000):
        rows.append(dict(company_number=f"{i:08d}", company_name=f"CO {i}",
                         company_status="Active", company_category="Private Limited Company",
                         accounts_category=cats[i % 5], sic_1="62020 - IT consultancy",
                         postcode="AB1 2CD", incorporation_date="01/01/2020"))
    df = pd.DataFrame(rows).sample(frac=1, random_state=shuffle_seed)
    p = tmp_path / f"toy_{shuffle_seed}.parquet"
    df.to_parquet(p, index=False)
    return str(p)


def _draw(path):
    con = duckdb.connect()
    sample.frame_view(con, path)
    return sample.draw_sample(con, n_per_stratum=10, seed="test")


def test_same_sample_regardless_of_row_order(tmp_path):
    a = _draw(_toy_parquet(tmp_path, 1))
    b = _draw(_toy_parquet(tmp_path, 2))
    assert list(a.company_number) == list(b.company_number)


def test_dormant_excluded_and_weights(tmp_path):
    s = _draw(_toy_parquet(tmp_path, 1))
    assert "DORMANT" not in set(s.accounts_category)
    assert len(s) == 40
    assert (s.design_weight == 400 / 10).all()     # 400 per stratum in toy frame
