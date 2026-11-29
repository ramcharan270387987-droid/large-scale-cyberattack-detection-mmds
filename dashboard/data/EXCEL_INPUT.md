# Excel autofill

Open **Interactive inference → Excel autofill**. Download either workbook, upload it, choose a data row, and click **Run inference**. Expand **Review or edit the 18 input features** if you want to change an imported value first.

- `mmds_duration_count.xlsx`: duration 1,000,000; forward packets 10; backward packets 5; other values zero.
- `mmds_higher_counts.xlsx`: duration 2,000,000; forward packets 100; backward packets 50; other values zero.

Both are synthetic demonstrations, not labelled normal/attack examples. For archived LR, their scores are approximately 0.12104 and 0.11821 respectively; both are below its 0.5 threshold. Different models answer different questions and may return different labels.

Keep the exact feature headers and their order on the `Features` sheet. Add up to 500 data rows. The upload limit is 1 MiB. Use finite numerical values from zero to 1e12, or blanks for stored training-median imputation. Formulas are not evaluated and cannot be used as feature values. Other worksheet content is not imported. Upload processing does not retrain models.

The dashboard depends on `openpyxl==3.1.5`, recorded in `dashboard/requirements.txt`.
