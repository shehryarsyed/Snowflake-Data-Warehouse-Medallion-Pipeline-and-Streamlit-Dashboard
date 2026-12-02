# Glassdoor Snowflake Warehouse

An end-to-end Snowflake data warehouse built on about 838,000 Glassdoor employee reviews across 428 companies (2008–2021). It uses a Bronze / Silver / Gold design, supports incremental loading, and includes a Streamlit dashboard and Snowflake Cortex AI features.

## Architecture

| Layer | Purpose | Key objects |
|-------|---------|-------------|
| Bronze | Raw CSV loaded as-is | `MY_STAGE`, `GLASSDOOR_CSV_FORMAT`, `GLASSDOOR_REVIEWS_RAW` |
| Silver | Cleaned data in a star schema | `GLASSDOOR_REVIEWS_CLEAN`, `DIM_COMPANY`, `DIM_DATE`, `DIM_JOB`, `DIM_LOCATION`, `FACT_GLASSDOOR_REVIEW` |
| Gold | Business reporting tables | `COMPANY_PERFORMANCE`, `SATISFACTION_DRIVERS`, `EMPLOYEE_SENTIMENT_TRENDS` |

Data flows Bronze to Silver (type casting, trimming, null handling, dimension merges) to Gold (aggregations via `MERGE`).

## Business questions (Gold layer)

1. How do companies compare in review volume and average workplace ratings?
2. Which satisfaction drivers matter most across companies with at least 50 reviews?
3. How have review volume and ratings changed over time?

## Incremental loading

1. A small CSV of new reviews lands in `MY_STAGE`.
2. A Snowpipe (`GLASSDOOR_INCREMENTAL_PIPE`) loads it into Bronze. The pipe is refreshed manually because internal stages do not support auto-ingest.
3. A stream (`GLASSDOOR_REVIEWS_STREAM`) captures the new Bronze rows.
4. The stored procedure `PROCESS_INCREMENTAL_REVIEWS` updates Silver and Gold.
5. A task (`TASK_PROCESS_INCREMENTAL`) can run the procedure automatically when the stream has data. It is created suspended.
6. Row counts are recorded before and after in `GOLD.LOAD_AUDIT` so the delta can be compared.

## Cortex AI features

- **AI SQL functions:** `AI_SENTIMENT`, `AI_CLASSIFY` and `SNOWFLAKE.CORTEX.SUMMARIZE` run on a combined `REVIEW_TEXT` column (headline, pros and cons).
- **Cortex Search:** `GLASSDOOR_REVIEW_SEARCH` provides semantic search over Bronze review text.
- **Cortex Analyst:** the `GLASSDOOR_ANALYST` semantic view sits on the Silver layer for natural-language questions.

These features require Cortex access on your Snowflake account and may be limited on trial accounts.

## Dashboard

A Streamlit app reads the Gold tables and shows three reports: company performance, satisfaction drivers, and monthly sentiment trends.

## Getting started

1. Create a Snowflake account and open Snowsight.
2. Download the Glassdoor reviews dataset from Kaggle. The data is not included in this repo.
3. Import `Project_Group_26.ipynb` as a Snowflake Notebook.
4. Update the usernames in the "Partner Access" cell.
5. Upload the dataset CSV to `DB_PROJECT_GROUP_26.BRONZE.MY_STAGE`.
6. Run the notebook cells in order.

## Tech stack

Snowflake (Snowsight Notebooks, Snowpipe, Streams, Tasks, Cortex), SQL, Python, Streamlit.
