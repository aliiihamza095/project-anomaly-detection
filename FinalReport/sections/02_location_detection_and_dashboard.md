<!-- Group 10 | Final report | Section file | Prepared by Tabraiz Khan with AI assistance (Claude); committed by Ali Hamza. -->

# Final report: location rule (V.B, VI.D) and dashboard (VIII)

Because location changes were the weakest area in Report 3, we added an optional ninth rule. Its value, move_rarity, is the negative logarithm of how often the user went from the previous login's place to this place in the training days. The classic impossible-travel rule was tried first, but on our data it caught almost nothing that the rare-location rule did not already catch, because the injected location changes are single logins and the usual trips are slow. The move rule is tuned on the validation days with the other thresholds, and the grid includes switching it off.


*D. Improving location detection*

Table VII shows what the move rule does as its threshold is lowered, with the other thresholds fixed. The location-change recall rises from 0.32 (rule off) to 0.47 at threshold 4.5 and 0.58 at 4.0, but the false positives rise from 10 to 22 and 39, and the F1-score falls. A threshold of 5.0 is slightly better on the test days (F1 0.904), but on the validation days it was not better than having no rule, so the tuning step kept the rule switched off. The honest conclusion is that this rule is a trade-off and not an improvement: location changes are only 15 % of the anomalies, so every extra false alarm costs more than the extra detections gain. We kept it as an optional high-sensitivity mode in the dashboard, for services where missing a location change is worse than a few extra alerts.

TABLE VII

<span class="smallcaps">Location move rule at different thresholds (test days)</span>

| **Move threshold** | **Precision** | **Recall** | **F1** | **False positives** | **Location-change recall** |
|--------------------|---------------|------------|--------|---------------------|----------------------------|
| off                | 0.917         | 0.874      | 0.895  | 10                  | 0.32                       |
| 5.0                | 0.919         | 0.89       | 0.904  | 10                  | 0.42                       |
| 4.5                | 0.838         | 0.898      | 0.867  | 22                  | 0.47                       |
| 4.0                | 0.748         | 0.913      | 0.823  | 39                  | 0.58                       |
| 3.5                | 0.6           | 0.921      | 0.727  | 78                  | 0.63                       |
| 3.0                | 0.399         | 0.945      | 0.561  | 181                 | 0.79                       |


**VIII. DASHBOARD**

The Streamlit dashboard [\[9\]](#ref_9) has six pages chosen from a sidebar menu. Overview shows key figures (logins, users, period, flagged logins, High alerts, precision, recall, F1-score and false alarms) and the charts. Dataset and EDA has six tabs: summary, time patterns, locations and devices, network and failures, anomalies and events, and a data preview. Alerts lists flagged logins with their reasons, filters by level and user, and downloads a CSV. User view shows one user's logins with the flagged ones marked. Model performance compares the detectors, including the Extended Isolation Forest. Analyze your own CSV lets a user upload a file with the required columns, set the sensitivity, and download the alerts and the full scored results; a demo file can be used instead. An optional high-sensitivity location mode switches on the move rule. The page needs at least 5 days and 200 baseline logins to build profiles.

The code has 15 automated tests (10 for the pipeline, including the Extended Isolation Forest and the move rule, and 5 for the upload analysis). The dashboard was also run with Streamlit's testing tool, which executes every page and raised no error, and the real server answered its health check.
