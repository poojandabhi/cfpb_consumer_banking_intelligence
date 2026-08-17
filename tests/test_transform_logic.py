import pandas as pd

def test_timely_response_mapping():
    s = pd.Series(["Yes", "No", None])
    mapped = s.eq("Yes")
    assert mapped.tolist() == [True, False, False]

def test_month_start_logic():
    dates = pd.to_datetime(pd.Series(["2026-08-17", "2026-08-01"]))
    month_start = dates.dt.to_period("M").dt.to_timestamp()
    assert month_start.iloc[0] == pd.Timestamp("2026-08-01")
    assert month_start.iloc[1] == pd.Timestamp("2026-08-01")
