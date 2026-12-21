# Demo script (about 8 minutes)

Before the demo: open a terminal in the project folder, activate the virtual environment, and run `streamlit run app.py`.
Keep the browser open at http://localhost:8501. Have `data/login_data.csv` ready for the upload step.

| Time | Who | What to show and say |
|---|---|---|
| 0:00 | Speaker 1 | Slide 1-3. Problem: a correct password is not proof of identity. Idea: learn each user's normal behavior and flag departures. |
| 1:30 | Speaker 1 | Slides 4-5. Data is synthetic (60 users, 45 days, 17,253 logins, 679 injected anomalies, 102 harmless events). Say why: no public labeled login data, and the brief asked for synthetic data. |
| 2:30 | Speaker 2 | Slides 6-8. Eight features, profile per user, statistical rules, Isolation Forest, Extended Isolation Forest, risk points (Low, Medium, High). |
| 4:00 | Speaker 2 | **Dashboard, Overview page.** Point to dataset size, flagged logins, High alerts, precision and recall. |
| 4:30 | Speaker 2 | **Dataset and EDA page.** Open "Time patterns" and "Anomalies and events". |
| 5:00 | Speaker 3 | **Alerts page.** Filter to High. Open one alert and read its reasons (for example unusual hour + new device + rare location). Then filter to Low and show a false alarm. |
| 5:45 | Speaker 3 | **User view.** Pick a user and show flagged logins on the hour-of-day plot. |
| 6:15 | Speaker 3 | **Analyze your own CSV.** Tick the demo box (or upload the file), press Run analysis, show the alerts and the download buttons. Mention the high-sensitivity location option. |
| 7:00 | Speaker 1 | Slides 9-12. Results table, ten-seed spread, what the forests miss, limits (synthetic data, small test set, remote users). |
| 7:45 | Speaker 1 | Conclusion and questions. |

## Likely questions and short answers

* **Why synthetic data?** The brief asks for it, and public login logs with labeled attacks were not available. Limits are stated in the report.
* **Why is the plain Isolation Forest weak?** It chooses one feature per split, and the yes-or-no new-device feature almost never helps (importance 0.000). The Extended Isolation Forest uses all features in each split and finds new-device events.
* **Does the location rule help?** It finds more location changes (recall 0.32 to 0.47 at threshold 4.5) but doubles the false alarms, so validation days did not choose it. It is an optional setting.
* **Is the test data used for tuning?** No. Thresholds are chosen on validation days only.
* **What would you do next?** Test on a public labeled login data set, add more history for new users, and re-check fairness for remote users.
