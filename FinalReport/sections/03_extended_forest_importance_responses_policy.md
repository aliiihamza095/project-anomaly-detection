<!-- Group 10 | Final report | Section file | Prepared by Tabraiz Khan with AI assistance (Claude); committed by Shoaib Haneef. -->

# Final report: Extended Isolation Forest (V.B), feature importance (VI.C), alerts, responses and policy (VII)

The Extended Isolation Forest replaces the axis-parallel splits of the Isolation Forest with random slanted splits that use all features at once, which removes score artifacts of the original [\[5, p. 1479\]](#ref_5). scikit-learn does not include it, so we wrote a small numpy version with the same settings (100 trees, sub-sample 256, full extension level) and standardized the features first. It was tuned the same way (quantile 0.98, validation F1 0.879).


*C. Which features and rules matter*

Table VI shows what is lost when one part is removed. For the rules, we dropped each rule and recomputed the F1-score on the test days. For the two forests, we shuffled one feature at a time and measured how much the PR AUC fell (mean of five shuffles). The new-device rule is the most valuable rule (F1 falls by 0.106). The failure-burst rule changed nothing on these days, since the failure bursts also trigger the hour, device and location rules. For the Isolation Forest, the new-device feature has no effect at all (0.0), which explains why it never finds new-device events: with one feature per split, a yes-or-no value almost never produces a useful split. The Extended Isolation Forest relies on it most (0.323). We did not separate the effect of the slanted splits from the effect of standardizing the features, so both may contribute to this difference.

TABLE VI

<span class="smallcaps">Loss when one rule or feature is removed (test days)</span>

| **Rule or feature**             | **Rules: F1 lost** | **Isolation Forest: PR AUC lost**      | **Extended IF: PR AUC lost**           |
|---------------------------------|--------------------|----------------------------------------|----------------------------------------|
| unusual hour (hour_dev, hour_z) | 0.064              | hour_dev 0.082, hour_z 0.091           | hour_dev 0.043, hour_z 0.088           |
| new device                      | 0.106              | 0.0                                    | 0.323                                  |
| rare location (loc_rarity)      | 0.027              | 0.089                                  | 0.065                                  |
| failed attempts and bursts      | 0.0                | failed_attempts 0.029, fails_10m 0.027 | failed_attempts 0.042, fails_10m 0.087 |
| round-trip time and login rate  | not a rule         | rtt_z 0.003, logins_60m 0.004          | rtt_z 0.003, logins_60m 0.02           |


**VII. ALERTS, RESPONSES AND ACCESS-CONTROL POLICY**

Every alert carries its level and its reasons. Table IX shows six real alerts from the test days, including one harmless event and one false alarm.

TABLE IX

<span class="smallcaps">Examples of alerts with reasons</span>

| **Login** | **Level** | **Reasons given by the system**                                                         | **What it was**            |
|-----------|-----------|-----------------------------------------------------------------------------------------|----------------------------|
| L014572   | High      | unusual hour (9.0 h); new device; rare location; burst of 3 failures; forest also flags | injected failed burst      |
| L014551   | High      | unusual hour (8.1 h); new device; forest also flags                                     | injected combined          |
| L014517   | Medium    | unusual hour (10.6 h); forest also flags                                                | injected unusual hour      |
| L015389   | Medium    | unusual hour (10.8 h); forest also flags                                                | harmless late night        |
| L014494   | Low       | new device                                                                              | injected new device        |
| L014763   | Low       | unusual combination of features (forest only)                                           | normal login (false alarm) |

The planned response depends on the level and follows the options in NIST guidance: ask the user to authenticate again, end the session, or notify support staff [\[2, Sec. 5.3, p. 57\]](#ref_2). The access-control policy below is proposed for a service that uses this detector.

1.  Low alert: allow the login, record it, and show the user a notice of the new device or place on the next visit.

2.  Medium alert: allow the login but ask for a second factor, and keep high-value actions (password change, payment) locked until it succeeds.

3.  High alert: block the session, require a second factor and a password reset, and notify the user and the security team.

4.  Failed-login burst: lock the account for a short time and slow further attempts, instead of locking it for good, so that an attacker cannot lock out the real user.

5.  Alerts that stay unresolved for 24 hours are escalated to a human analyst.

6.  A user who confirms a new device or trip can have it added to the profile, so that the same event is not flagged again.

7.  Only the security team may read the detailed logs, and the reasons shown to users must not reveal exact thresholds.

8.  Logs and profiles are kept only as long as needed for security, and thresholds are reviewed every month using the confirmed false alarms.
