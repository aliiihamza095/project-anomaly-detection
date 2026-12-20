<!-- Group 10 | Report 3 | Sections I, II, III.A, IV | Owner: Tabraiz Khan -->

**I. INTRODUCTION**

This report describes how far the implementation has come. Since Report 2 we have turned the design and the first prototype into a small Python project with separate modules, a tuned and tested pipeline, and a Streamlit dashboard. We also changed the evaluation: thresholds are now chosen on separate validation days, and the final scores come from days that neither the profiles nor the thresholds have seen.

All data is still synthetic and is produced by our own generator script with a fixed seed. The idea behind the system is the one used in user behavior analytics: each user's normal behavior is described by a profile, and logins that depart from it are flagged [1].

Section II gives an overview of the project and Section III describes the modules. Sections IV and V present the experimental setup and the preliminary results, Section VI shows the explanations and risk levels, and Sections VII and VIII cover the dashboard and the tests. Section IX describes the repository, Section X lists the challenges, and Section XI gives the plan for the remaining two weeks.

**II. IMPLEMENTATION OVERVIEW**

*A. Project structure*

The code is organized so that every component of the design in Report 2 is one file. Table I lists them. All of them are working and are exercised by the end-to-end run.

TABLE I

Modules of the prototype

| **File** | **Purpose** | **Status** |
| --- | --- | --- |
| src/generator.py | Generates the synthetic dataset (normal users, injected anomalies, harmless unusual events). | Working |
| src/preprocess.py | Loads the CSV and splits it by time into training, validation and test days. | Working |
| src/profiles.py | Builds every user’s normal profile from the training days. | Working |
| src/features.py | Computes the eight features for every login. | Working |
| src/detectors.py | Statistical (z-score and rules) detector and Isolation Forest detector. | Working |
| src/risk.py | Risk points, risk levels and reasons for every alert. | Working |
| src/evaluation.py | Precision, recall, F1-score, confusion matrix and per-type recall. | Working |
| src/pipeline.py, scripts/run_pipeline.py | Runs all steps end to end and saves metrics, alerts and figures. | Working |
| app.py, src/plots.py | Streamlit dashboard and the charts it shares with the report. | Working |
| tests/test_pipeline.py | Eight unit and end-to-end tests (pytest). | Working |

*B. Running the project*

From the project folder in VS Code, the steps are: create a virtual environment and run pip install -r requirements.txt; run python scripts/run_pipeline.py to produce the results; run python -m pytest -q for the tests; and run streamlit run app.py to open the dashboard. The README in the repository lists the same steps.

*C. Changes since Report 2*

- The two scripts of Report 2 were split into the modules above, and the generator now produces exactly the same file as before when called with seed 42.

- The timeline is split three ways instead of two: training days, validation days for choosing thresholds, and test days for the final scores.

- A combined risk score was added, so that every alert gets a Low, Medium or High level and a list of reasons.

- A dashboard and automated tests were added.

*A. Data generator*

The generator is now a function, generate(seed), that returns the login records and the list of users. It injects labeled anomalies into otherwise normal records, the idea used by Komadina et al. [2, pp. 9–11], and it simulates users with daily routines and attacks at random times, as Landauer et al. do [3, p. 408]. The same seed always gives the same data, which a test checks.

**IV. EXPERIMENTAL SETUP**

Table II shows how the 45 days are split. The profiles and the Isolation Forest use the training days only. The validation days are used to choose thresholds, and the test days give the final scores.

TABLE II

Time split of the data

| **Period** | **Dates** | **Rows** | **Anomalies** | **Harmless events** | **Used for** |
| --- | --- | --- | --- | --- | --- |
| Training | 1 Sep to 1 Oct | 11,884 | 425 | 66 | Profiles, forest |
| Validation | 2 Oct to 8 Oct | 2,573 | 127 | 15 | Thresholds |
| Test | 9 Oct to 15 Oct | 2,796 | 127 | 21 | Final scores |

For the statistical detector, we tried 48 combinations of three thresholds: the hour distance (2.5, 3, 3.5 or 4 spreads), the location rarity (3.5, 4.6 or 5.0) and the number of failures within 10 minutes (3, 4, 5 or 6). For the Isolation Forest we tried eight quantiles of the training scores, from 0.90 to 0.99. In both cases the setting with the highest F1-score on the validation days was kept. The labels are used for this choice and for scoring, and never as input to a detector.
