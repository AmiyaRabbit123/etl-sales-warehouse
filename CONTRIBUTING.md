# Contributing

Thanks for your interest! This is a personal learning project, kept
standard-library-only so it runs anywhere.

## Run it

```bash
python3 -m etl_pipeline run
python3 -m etl_pipeline report
python3 -m unittest discover -s tests -v
```

## Guidelines

- Standard library only; no new dependencies.
- Bad input rows must go to the reject file with a reason, never crash
  the pipeline or silently disappear.
- Loads must stay idempotent: re-running must not duplicate facts.
- Add a test for any new transform rule, load behaviour or report query.
- Sample data must stay fictional.

Fork, branch, make your change, run the tests, and open a pull request
describing what changed and why.
