# Excel autofill examples

Both workbooks now contain **18 populated, non-zero numerical features** rather than sparse duration/count checks.

1. `mmds_duration_count.xlsx`: synthetic bidirectional exchange, 2 seconds, 24 forward packets and 20 backward packets; 34,400 total bytes.
2. `mmds_higher_counts.xlsx`: synthetic short high-packet-rate burst, 0.5 seconds, 900 forward packets and 100 backward packets; 66,000 total bytes.

The filenames are retained so existing download links still work. Packet rates, byte rates, directional byte totals, mean packet lengths and down/up ratios are derived consistently. Packet-length standard deviation uses the synthetic packet lengths and the sample-standard-deviation definition. Timing summaries use illustrative intervals; extraction conventions may vary. TCP flag counts can overlap within packets.

These are synthetic feature demonstrations, not captured traffic or verified benign/attack cases. They are intended to demonstrate real inference, including model disagreement, without pretending to establish ground truth.

## Actual archived-model outputs

| Example | Logistic Regression | Random Forest | K-Means |
|---|---|---|---|
| Bidirectional exchange | ATTACK; score rounds to 1.0 | BENIGN; 0.30001 | NOVEL; squared distance 335.1130 |
| High-packet-rate burst | BENIGN; score rounds to 0.0 | BENIGN; 0.24892 | NOVEL; squared distance 2550.7133 |

Saturated LR scores do not establish certainty, and a novelty flag is not attack probability. The outputs show the actual limitations and differences of the archived models. Do not rename these files "known benign" or "known attack" based on their predictions.

Each workbook includes a `Features` sheet and an `Instructions` sheet with actual model outputs. Full numerical inputs and outputs are recorded in `excel_demo_results.json`.

## Use

Open **Interactive inference → Excel autofill**. Download either example, upload it, choose data row 1, and click **Run inference**. Expand **Review or edit the 18 input features** if needed.

Keep the exact feature headers and order. The upload limit is 1 MiB and 500 data rows. Use finite numeric values from zero to 1e12, or blanks for training-median imputation. Formulas are not evaluated. Uploading does not retrain models.

Rebuild the files from the repository root with `PYTHONPATH=. python scripts/build_excel_demo_examples.py` in the authoring environment with openpyxl installed. This only constructs examples and scores frozen models; it does not train models or run Spark.
