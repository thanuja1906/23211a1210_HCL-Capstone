# Viva Questions and Answers: Placement Analytics (PySpark)

## Project basics
**1. What does your project do?**
It loads student, assessment, company and application data, cleans it, joins it and produces department-wise, company-wise and overall placement reports using PySpark DataFrames and Spark SQL, then saves them as CSV and Parquet.

**2. Why PySpark instead of Pandas?**
Pandas runs on one machine's memory. PySpark spreads the work across cores or a cluster, so the same code scales to millions of records. For this small sample either works; PySpark is used to demonstrate a scalable pipeline.

**3. Why did you define schemas explicitly?**
`inferSchema` needs an extra pass over the data and can guess wrong. An explicit schema is faster, predictable, and bad values become null instead of changing a column's type.

## Spark concepts
**4. Transformation vs action?**
Transformations (`select`, `filter`, `join`, `groupBy`) are lazy and only build a plan. Actions (`count`, `show`, `write`, `collect`) trigger execution.

**5. What is lazy evaluation and why is it useful?**
Spark waits until an action, then optimises the whole plan (Catalyst optimizer) before running, for example pushing filters down and pruning columns.

**6. What does `cache()` do and why did you use it?**
It keeps a DataFrame in memory after first computation. `student_profile` and `app_full` are reused many times, so caching avoids recomputing the joins.

**7. What are narrow and wide transformations?**
Narrow ones (`filter`, `select`) work within a partition. Wide ones (`groupBy`, `join`, window with `partitionBy`) need a shuffle across partitions, which is more expensive.

**8. What is `spark.sql.shuffle.partitions`?**
The number of partitions after a shuffle (default 200). I set it to 4 because the data is tiny and 200 tasks would be wasteful.

**9. Explain `coalesce(1)` when writing CSV.**
It merges the output into one partition so each report is a single CSV file. Fine for small reports; not for large data.

**10. Why Parquet?**
It is columnar and compressed, keeps the schema, and is much faster to read for analytics. I partitioned it by department so queries filtering on department read less data.

## Joins and cleaning
**11. Explain `left_anti` and `left_semi`.**
`left_anti` keeps left rows with no match (used to find applications with unknown companies/students). `left_semi` keeps left rows that do have a match, without adding right columns (used to remove orphans).

**12. Why quarantine bad rows instead of deleting them?**
So nothing is silently lost. The quarantine file lets the placement cell fix the source data, and the counts reconcile.

**13. How did you remove duplicate students?**
With `row_number()` over a window partitioned by `student_id` ordered by CGPA descending, keeping row 1. `dropDuplicates` would not let me choose which row to keep.

**14. How did you handle missing assessment scores?**
The average is computed only over scores that exist, and a `missing_score_flag` marks those students. A student who took no assessment has a null average and is not treated as scoring zero.

**15. How did you standardise department names?**
Trimmed and lower-cased the text, then looked it up in a mapping (`cse`, `Computer Science` -> `CSE`). Unmatched or blank values become `UNKNOWN`.

## Window functions and SQL
**16. `row_number` vs `rank` vs `dense_rank`?**
`row_number` gives unique numbers even on ties. `rank` gives ties the same number and skips the next ones (1,2,2,4). `dense_rank` gives ties the same number without gaps (1,2,2,3). Company rankings use `dense_rank` because several companies tie on selections.

**17. Where did you use window functions?**
Deduplicating students, ranking companies by selections, top-3 students per department by assessment score, the top-N company report and the running (cumulative) selections by month.

**18. How do you register a DataFrame for SQL?**
`df.createOrReplaceTempView("name")`, then `spark.sql("SELECT ... FROM name")`. The view lasts only for the Spark session.

## Results and design decisions
**19. How is a "placed student" defined and why `countDistinct`?**
A student with at least one `Selected` application. A student may get several offers, so distinct students are counted (45 placed students from 50 selected applications).

**20. How is placement rate calculated?**
Placed students divided by total students in the department, as a percentage. Overall rate is also shown against eligible students (33.33%).

**21. What is "eligible"?**
CGPA >= 6.0 and backlogs <= 1, set as constants at the top of the script so they are easy to change.

**22. What are the limitations of your project?**
Synthetic data, so results are not real insights; one graduation year so no year-wise comparison; eligibility rule is an assumption; it runs in local mode, not on a cluster.

**23. How would you scale it to millions of records?**
Run on a cluster (YARN/Kubernetes/Databricks), read from distributed storage instead of local CSV, remove `coalesce(1)`, tune shuffle partitions, and broadcast the small `companies` table in joins.

**24. How would you test the pipeline?**
Unit tests for each cleaning function (10 included), reconciliation checks on row counts, and comparing the DataFrame result with the Spark SQL result for the same metric.

**25. Where did you use GitHub Copilot, and what did you verify?**
(Answer honestly in your own words. Good points: used it for boilerplate and test scaffolding, then reviewed every line, ran the tests and checked outputs against hand calculations.)
