<!-- Group 10 | Report 3 | Sections VII, VIII | Owner: Ali Hamza -->

**VII. DASHBOARD**

The Streamlit dashboard (app.py) has four tabs. Overview shows the main metrics and the alerts by risk level. Alerts lists the flagged logins with their reasons and lets the user download them as a CSV file. User view shows one user's logins over the days with the flagged ones marked, and Evaluation compares the three detectors with a table, the recall by type and the confusion matrix. The sidebar filters the period, the risk levels and the user. Fig. 4 is the user view for U037, made by the same plotting function that the dashboard calls.

Fig. 4. Hour of day of the logins of user U037, with flagged logins coloured by risk level.

The dashboard follows the optional dashboard idea in the brief, which asks for alerts by risk level and by user. The streamlit library runs the whole app with one command [9].

**VIII. TESTING**

Table VIII lists the automated tests. All eight pass in roughly ten seconds. In addition, the dashboard was run with Streamlit’s own testing tool, which executes the whole script and reports errors, and no error was raised, including after changing the filters. The real server was also started and answered its health check.

TABLE VIII

Automated tests

| **Test** | **What it checks** |
| --- | --- |
| generator is reproducible | The same seed gives identical data and a different seed gives different data. |
| dataset meets the brief | At least 10,000 records, at least 50 users, the required fields, and no missing values. |
| circular hour handles midnight | Login hours around midnight give an average near midnight and not near noon. |
| profiles and features | Every training user has a profile, and the eight features have no missing values. |
| statistical detector rules | A burst of failures and a new device are flagged, while a normal login is not. |
| risk levels | Points map to None, Low, Medium and High correctly, and the Isolation Forest adds a point. |
| evaluation metrics | Precision, recall and the confusion matrix are right on a small hand-made example. |
| end-to-end pipeline | The full run finishes, writes its result files, and gives sensible scores. |
