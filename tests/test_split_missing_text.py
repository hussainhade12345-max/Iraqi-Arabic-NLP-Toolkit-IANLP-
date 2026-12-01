import numpy as np
import pandas as pd
import pytest

from iraqi_nlp import split_dataset, detect_data_leakage


@pytest.mark.parametrize("missing", [None, np.nan, pd.NA])
@pytest.mark.parametrize("index", [None, [11, 23, 37, 41, 59], [7, 7, 7, 7, 7]])
def test_split_preserves_missing_rows_and_deduplicates_known_text(missing, index):
    df = pd.DataFrame({
        "text": ["أهلا", missing, "اهلا", missing, "بغداد"],
        "row_id": [0, 1, 2, 3, 4],
    }, index=index)
    original = df.copy(deep=True)
    splits = split_dataset(df)
    combined = pd.concat(splits, ignore_index=True)
    assert sorted(combined["row_id"]) == [0, 1, 3, 4]
    assert combined["text"].isna().sum() == 2
    assert not detect_data_leakage(*splits)["has_leakage"]
    pd.testing.assert_frame_equal(df, original)
    for actual, repeated in zip(splits, split_dataset(df)):
        pd.testing.assert_frame_equal(actual, repeated)


def test_split_all_missing_text_retains_every_record():
    df = pd.DataFrame({"text": [None, np.nan, pd.NA], "row_id": [0, 1, 2]})
    assert sorted(pd.concat(split_dataset(df))["row_id"]) == [0, 1, 2]


def test_split_without_deduplication_retains_duplicates_and_missing():
    df = pd.DataFrame({"text": ["أهلا", None, "اهلا"], "row_id": [0, 1, 2]})
    splits = split_dataset(df, deduplicate_by_text=False)
    assert sorted(pd.concat(splits)["row_id"]) == [0, 1, 2]
