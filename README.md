# Sales lakehouse lab

Small complete Sales.csv snapshots only. The driver reads UTF-8 CSV into memory from /Volumes/databricksmaster/bronze/raw_files/Sales.csv. Both targets share the file. Keep it unchanged during promotion. No data files in Git.
Headers normalize to lowercase. Item_Weight is required. Blank weights become null. Other weights must fit a positive decimal(18,6). Confirm this business rule before enabling CD. No deduplication. Bronze and Silver are derived from the same snapshot in memory. Gold profiles weights, not revenue. Three independent Delta overwrites are not a cross-table transaction.

## First PR
From this folder run python -m unittest discover -s tests -v.
Create an empty private GitHub repo. If using the ZIP, first run git init -b main, git add . and git commit -m "Initial sales lab".
Run git remote add origin https://github.com/OWNER/sales-lakehouse.git then git push -u origin main.
Protect main where supported. Require the test check and PR review. Create git switch -c feature/weight-rule, add a test and change the rule, commit, push and open a PR. PRs run offline tests only. Cloud jobs are disabled by default.

## Azure Databricks bootstrap
Run setup.sql once as an administrator. Use a distinct Databricks service principal per environment with workspace access, a writable workspace home, permission to create jobs and attach to compatible UC compute (14.3 LTS or newer, running, standard access or dedicated to that principal). Provide CAN RESTART if automatic start is intended. Do not use a personal dedicated cluster assigned to a different user.
Grant USE CATALOG on databricksmaster, USE SCHEMA on bronze and READ VOLUME on bronze.raw_files. Grant USE SCHEMA and CREATE TABLE only on the corresponding lab schema. The job principal should own its output tables.
In GitHub Settings > Environments create dev and prod, restrict both to main and configure prod required reviewers where supported. In each set variables DATABRICKS_HOST (https workspace URL), DATABRICKS_CLIENT_ID (principal application ID), CLUSTER_ID.
Create one Databricks service principal federation policy per identity. Issuer https://token.actions.githubusercontent.com, audience = Azure Databricks account ID (default). Match the exact GitHub sub claim. For new repos use repo:OWNER@OWNER_ID/sales-lakehouse@REPO_ID:environment:dev or the same with :prod. Older repos may omit both @ID suffixes. Match case exactly. No PAT.
https://learn.microsoft.com/en-us/azure/databricks/dev-tools/auth/provider-github

## Release
Only after setup set GitHub repository variable ENABLE_CD=true. Push to main validates, deploys and runs dev. Actions > Sales > Run workflow on main with promote checked repeats dev then deploys and executes the same commit in prod. This consumes compute. No schedule. Verify _revision and row_count in gold_profile for that target. If a run fails inspect Jobs, resolve the cause and rerun the complete snapshot. For code rollback revert the PR and promote again. Restoring historical data also requires the prior source snapshot or retained Delta versions.

