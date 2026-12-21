<!-- Group 10 | Report 3 | Sections III.D-E, V, VI | Owner: Shoaib Haneef -->

**III. IMPLEMENTED MODULES (parts D and E)**

*D. Risk points, levels and reasons*

Every statistical rule that fires adds one point, and the Isolation Forest adds one more if it flags the login. One point is a Low alert, two points Medium, and three or more High. The reasons are generated from the rules that fired, for example an unusual hour or a new device, plus a note when the Isolation Forest also flags the login. The planned responses follow the options in the NIST guidance: ask the user to authenticate again, end the session, or notify support staff [4, Sec. 5.3, p. 57].

*E. Evaluation*

The evaluation module is the only place that reads the label columns. It reports precision, recall, F1-score, the confusion matrix, the area under the precision-recall curve, the percentage of false positives, the recall for each anomaly type, and how many harmless events were flagged. Using several metrics matters because one number such as accuracy hides too much [7, p. 78690].

**V. PRELIMINARY RESULTS**

*A. Chosen settings*

TABLE III

Settings chosen on the validation days

| **Detector** | **Setting** | **Validation F1-score** |
| --- | --- | --- |
| Statistical | hour distance > 2.5 spreads; location rarity > 5; 3 or more failures in 10 minutes | 0.876 |
| Isolation Forest | flag above the 0.98 quantile of training scores | 0.657 |

*B. Overall results on the test days*

Table IV and Fig. 1 compare the detectors on the 2,796 test logins, of which 127 are injected anomalies. The statistical detector reached an F1-score of 0.895. The Isolation Forest was precise (0.923) but found only 57% of the anomalies. Using both together (the combined detector) gave the same recall as the rules alone (0.874) and slightly lower precision (0.888), because the forest added 4 false alarms and no new true detections on these days.

TABLE IV

Results on the test days

| **Detector** | **Precision** | **Recall** | **F1** | **PR AUC** | **FP** | **FN** | **FP %** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Statistical | 0.917 | 0.874 | 0.895 | 0.849 | 10 | 16 | 0.37% |
| Isolation Forest | 0.923 | 0.567 | 0.702 | 0.707 | 6 | 55 | 0.22% |
| Combined | 0.888 | 0.874 | 0.881 | 0.9 | 14 | 16 | 0.52% |

FP is the number of normal logins flagged, FN the number of anomalies missed, and FP % the share of normal test logins that were flagged.

Fig. 1. Precision-recall curves on the test days.

*C. Results by anomaly type*

Fig. 2 shows the recall for each type. Failed bursts, takeovers after a burst, and new-device events were found by the rules with recall 1.0, and combined events as well. Unusual hours were found at 0.83 by the rules and 0.33 by the forest. Location changes were the hardest type: the rules found 0.32 of them and the forest 0.05, because VPN and another city are normal for some users. The forest found none of the new-device events (recall 0), probably because one yes-or-no feature has little weight among eight features.

Fig. 2. Recall for each anomaly type on the test days.

*D. Harmless unusual events*

Table V shows how many of the harmless events in the test days were flagged. Late sessions and new phones are flagged by the rules, which is the price of a rule that reacts to any new device or unusual hour. Travel was not flagged by any detector on these days.

TABLE V

Harmless events flagged on the test days

| **Event** | **Records** | **Statistical** | **Isolation Forest** | **Combined** |
| --- | --- | --- | --- | --- |
| late night | 2 | 100% | 100% | 100% |
| new phone | 8 | 100% | 0% | 100% |
| travel | 11 | 0% | 0% | 0% |

*E. Risk levels*

Table VI and Fig. 3 show the alerts of the combined detector by risk level. The High level was clean: all 62 High alerts were injected anomalies. The Medium level had a precision of 0.846 and the Low level 0.76. This suggests that the risk points are useful for ordering alerts, since an analyst could start with High alerts and be right every time on these days.

TABLE VI

Alerts by risk level on the test days

| **Risk level** | **Alerts** | **Injected anomalies** | **Harmless events** | **Precision** |
| --- | --- | --- | --- | --- |
| Low | 50 | 38 | 8 | 0.76 |
| Medium | 13 | 11 | 2 | 0.846 |
| High | 62 | 62 | 0 | 1 |

Fig. 3. Alerts of the combined detector by risk level, split by what the login really was.

*F. Comparison with the literature*

The pattern is similar to what Komadina et al. found when they injected attacks into firewall logs: unsupervised methods struggled with anomalies that were made to blend in, and rules or supervised models did better [2, p. 23]. Our forest behaves the same way, being precise on obvious cases and weak on subtle ones. Benova and Hudec also used an Isolation Forest on user activity, but their data had no labels, so they could not report precision or recall [8, pp. 6, 21].

**VI. EXPLANATIONS AND ALERT LEVELS**

Every alert carries its risk level and the reasons it was raised. Table VII shows six real alerts from the test days: two High, two Medium and two Low, including one harmless event and one false alarm.

TABLE VII

Examples of alerts with reasons

| **Login** | **Level** | **Reasons given by the system** | **What it really was** |
| --- | --- | --- | --- |
| L014572 | High | unusual hour (9.0 h from the user's usual time); new device; rare location (foreign_unknown); burst of 3 failed logins in 10 minutes; also unusual overall (Isolation Forest) | injected failed burst |
| L014551 | High | unusual hour (8.1 h from the user's usual time); new device; also unusual overall (Isolation Forest) | injected combined |
| L014517 | Medium | unusual hour (10.6 h from the user's usual time); also unusual overall (Isolation Forest) | injected unusual hour |
| L015389 | Medium | unusual hour (10.8 h from the user's usual time); also unusual overall (Isolation Forest) | harmless late night |
| L014494 | Low | new device | injected new device |
| L014763 | Low | unusual combination of features (Isolation Forest) | normal login (false alarm) |

The reasons come straight from the rules and the forest, so they are short and easy to check. A weakness is that the forest alone can only say that the login looks unusual overall, as in the last example, which does not tell an analyst much.
