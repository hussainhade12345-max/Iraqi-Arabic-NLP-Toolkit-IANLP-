# Missing text in split_dataset

The deduplication correction is already present in upstream commit
39f08cbb35b0587a4e73da9d52a4a7b3e0fd83e7. This follow-up adds regression
coverage and documents the behavior; it does not replace that implementation.

## Intended behavior

With deduplicate_by_text=True, each input row receives a normalized key.
Only duplicated non-null keys are removed, keeping the first occurrence.
None, NumPy NaN and pandas.NA are retained as distinct input records. Two
unknown texts do not establish that the underlying records are duplicates.
The boolean mask is applied by row position, including with repeated index
labels. The input DataFrame is not modified. Disabling deduplication retains
both known duplicates and missing-text records.

## Validation and training

Preservation is not approval for training. split_dataset does not validate
training eligibility, impute text, or enforce a validation report. The existing
validate_dataframe_schema reports null text as an error and sets is_valid=False.
Callers should validate and explicitly reject, repair or remove invalid records
before fitting a model. For example:

```python
from iraqi_nlp import validate_dataframe_schema, split_dataset

report = validate_dataframe_schema(df, required_columns=['text'])
if not report.is_valid:
    raise ValueError(report.errors)
train, validation, test = split_dataset(df)
```

Applications that need to retain raw records for auditing can keep those records
separately, then validate the training candidate data. The leakage detector
ignores missing text; a no-leakage result therefore only concerns known
normalized texts and does not certify that unknown records are unrelated.

## Compatibility

The follow-up leaves the signature, defaults, return types and production
filtering code unchanged. It adds no runtime dependencies. Regression tests use
the existing numpy/pandas packages and pytest as a development dependency.
Observed passing versions are listed in the accompanying execution log. A local
Python 3.12 run does not certify every Python >=3.8 or pandas version.
The tests do not evaluate model quality or the complete training workflow.
The existing stratify_col behavior and split-ratio handling are outside scope.

## Tests and authorship

The 11 regression cases were originally prepared with ChatGPT assistance for
Henryk Sobon's report, filed publicly as issue #7. Nine parameterized cases
combine three missing-value representations with three index configurations.
Two additional cases cover all-missing text and deduplication disabled.
The original implementation is the negative control.
The repository's original authorship and licenses are preserved.
