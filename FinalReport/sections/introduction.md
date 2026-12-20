<!-- Group 10 | Final report | Section file | Owner: Tabraiz Khan -->

**Information Security (CS-507)**

BS Data Science, 5th Semester

**Login Behavior Anomaly Detection**

Building Normal Login Profiles and Detecting Unusual Time, Device, Frequency and Location Patterns

**Final Report**

**Group 10**

| **Name**      | **Registration No.** |
|---------------|----------------------|
| Tabraiz Khan  | 2024-UAM-4627        |
| Ali Hamza     | 2024-UAM-4604        |
| Shoaib Haneef | 2024-UAM-4645        |

Instructor: Hafeez Ahmad

December 2026

**Login Behavior Anomaly Detection with Per-User Profiles, Isolation Forest and Risk Levels**

*Tabraiz Khan, Ali Hamza and Shoaib Haneef (Group 10), CS-507 Information Security*

**Abstract—**Accounts that are taken over often look normal at the moment of login, because the attacker has the right password. This report describes a system that learns what is normal for each user and flags logins that do not fit, using time of day, device, location, network delay and bursts of failed attempts. We generated a synthetic dataset of 17,253 logins from 60 users over 45 days, with 679 injected anomalies of six kinds and 102 harmless unusual events such as travel. A statistical rule detector, an Isolation Forest, an Extended Isolation Forest, and combined detectors with Low, Medium and High risk levels were built and compared on seven test days that were not used for fitting or tuning. The rule detector reached an F1-score of 0.895, the Isolation Forest 0.702, the Extended Isolation Forest 0.835 and the combined detector 0.881 (0.896 with the extended forest); all 62 High alerts were real anomalies. Over ten different data seeds the combined F1-score was 0.824 ± 0.053. The weakest areas were location changes and users who work remotely, and a rule for unusual moves between places raised location recall only at the cost of many false alarms. The report also gives the alert responses, an access-control policy, a Streamlit dashboard, and a discussion of privacy, fairness and limits.

**Index Terms—**anomaly detection, login security, user behavior analytics, Isolation Forest, account takeover, synthetic data.

**I. INTRODUCTION**

A login system has to decide whether the person at the door is really the account owner. Passwords can be guessed, stolen or reused, so a correct password is no longer proof. User and entity behavior analytics (UEBA) adds a second view: it builds a profile of how each user normally behaves and raises an alert when a login departs from it [\[1\]](#ref_1). NIST also lists session characteristics such as device and location as signals for detecting fraud and for deciding on a response [\[2, Sec. 5.3, p. 57\]](#ref_2).

This project follows the brief for CS-507. The five objectives were: (O1) build normal login profiles; (O2) detect unusual time, device, frequency and location patterns; (O3) compare a statistical method with unsupervised machine-learning methods; (O4) assign risk levels and explanations to alerts; and (O5) propose responses and an access-control policy, while discussing privacy, fairness and limits.

The contributions of this report are: a reproducible synthetic dataset with labeled attacks and harmless unusual events; a pipeline with profiles, eight features, three detectors and risk levels, including our own implementation of the Extended Isolation Forest; an evaluation that tunes on validation days and scores on separate test days, repeated over ten seeds, with a study of the location rule and of feature importance; a dashboard that can also analyze an uploaded CSV file; and a response plan and policy. Section II reviews related work, Section III gives the threat model, Sections IV and V describe the data and the system, Section VI presents the results, Sections VII to X cover responses, the dashboard, discussion and limitations, and Section XI concludes.

**II. RELATED WORK**

Landauer et al. published a log data set built for UEBA in cloud computing, with normal user behavior and injected attacks, and note that real labeled login data is rarely available [\[1\]](#ref_1). The same group built a simulation testbed that generates log data with users following daily routines and attacks inserted at random times, which supports our decision to generate data ourselves [\[3, p. 408\]](#ref_3). Komadina et al. injected artificial attacks into firewall logs and compared detection approaches; unsupervised methods struggled with attacks designed to blend in, while rules and supervised models did better [\[4, p. 23\]](#ref_4).

The Isolation Forest isolates anomalies with random splits instead of modelling normal data, and the Extended Isolation Forest removes some score artifacts of axis-parallel splits [\[5, p. 1479\]](#ref_5). Benova and Hudec applied an Isolation Forest to user activity in web server logs, but their data was unlabeled, so no precision or recall could be reported [\[6, pp. 6, 21\]](#ref_6). A systematic review of machine learning for anomaly detection stresses that several metrics are needed because a single number such as accuracy hides too much [\[7, p. 78690\]](#ref_7). Our work differs by combining per-user profiles, a rule detector and a forest with explicit risk levels, and by measuring all of them against known labels.

**III. THREAT MODEL**

We assume an attacker who may know or have stolen a valid password, and who logs in from a place or device the user does not normally use. We assume the logs themselves are trustworthy and that the detector sees every login attempt. Attacks on the log pipeline and on the user's device are out of scope. Table I lists the six anomaly patterns that were injected and the real-world attacks they stand for.

TABLE I

<span class="smallcaps">Injected attack patterns and what they represent</span>

| **Pattern**          | **What is injected**                               | **Real-world meaning**                         |
|----------------------|----------------------------------------------------|------------------------------------------------|
| unusual_hour         | Login far from the user's usual hours              | Stolen credentials used while the owner sleeps |
| new_device           | Login from a device never seen before              | Attacker's own machine                         |
| location_change      | Login from a rare place (VPN, other city, foreign) | Remote attacker                                |
| combined             | Unusual hour, new device and rare place together   | Full account takeover                          |
| failed_burst         | Several failures in a few minutes                  | Brute force or password guessing               |
| takeover_after_burst | Burst of failures followed by a success            | Guessed password finally works                 |

Harmless unusual events were also injected: travel (a new place), a new phone (a new device) and a late night session. They are not attacks. A good system should not raise the alarm for them, or should at least rank them low.

**IV. DATASET**

The brief asks for synthetic or public data, and a realistic public login log with labels was not available to us, so we generated our own with a Python script and the fixed seed 42. The dataset has 17,253 logins from 60 fictional users over 45 days starting on 1 September 2026. Each record has 15 fields (Appendix B), including the user, time, device, operating system, browser, location category, an IP address, the round-trip time, the result and the number of failed attempts. IP addresses come only from the documentation ranges reserved for examples, so no real address appears.

Users follow four routines (Table II): day shift, evening, night shift, and remote or mixed. Each has a usual login hour with some spread, one to three devices, and a mix of locations such as campus, home city, VPN or branch office. Network delay depends on the location. There are 679 anomalies (3.94 %) of the six kinds in Table I and 102 harmless events. The labels are saved in separate columns and used only for scoring.

TABLE II

<span class="smallcaps">User types in the synthetic data</span>

| **User type** | **Users** | **Typical behavior**                                              |
|---------------|-----------|-------------------------------------------------------------------|
| day_shift     | 25        | Logins mainly during the working day, mostly campus and home city |
| evening       | 15        | Logins in the evening, mostly home city                           |
| night_shift   | 10        | Logins around night hours                                         |
| remote_mixed  | 10        | Spread-out hours, VPN and other cities are normal                 |


Fig. 1. Hour of day of the logins for each user type.


Fig. 2. Distribution of injected anomalies and harmless events.

The data is split by time (Table III). The first 31 days train the profiles and the forest, the next 7 days are used to choose thresholds, and the last 7 days give the final scores. A time split is used because a deployed system learns from the past and judges the future.

TABLE III

<span class="smallcaps">Time split of the data</span>

| **Period** | **Dates**      | **Rows** | **Anomalies** | **Used for**        |
|------------|----------------|----------|---------------|---------------------|
| Training   | 1 Sep – 1 Oct  | 11,884   | 425           | Profiles and forest |
| Validation | 2 Oct – 8 Oct  | 2,573    | 127           | Choosing thresholds |
| Test       | 9 Oct – 15 Oct | 2,796    | 127           | Final scores        |

**V. SYSTEM DESIGN**

Fig. 3 shows the pipeline. The generator or an uploaded CSV file feeds a preprocessing step that splits the days. Profiles are built from the training days, eight features are computed for every login, and the two detectors score them. The risk module combines the results into a level and reasons, the evaluation module compares alerts with the labels, and the dashboard shows everything.


Fig. 3. Architecture of the system.

*A. Profiles and features*

A profile stores, for each user, the average login hour and its spread on a circular 24-hour scale (so that 23:00 and 01:00 are close), the devices used, how often each location category appears, and the usual round-trip time for each location. Table IV lists the eight features and one extra value used by the location rule.

TABLE IV

<span class="smallcaps">Features computed for every login</span>

| **Feature**     | **Meaning**                                                                                                                               |
|-----------------|-------------------------------------------------------------------------------------------------------------------------------------------|
| hour_dev        | Hours away from the user's usual hour (circular)                                                                                          |
| hour_z          | The same distance in units of the user's spread                                                                                           |
| new_device      | 1 if the device was never seen in training                                                                                                |
| loc_rarity      | How rare the location category is for this user                                                                                           |
| failed_attempts | Failed tries before this login                                                                                                            |
| rtt_z           | Round-trip time compared with the usual time at that location                                                                             |
| fails_10m       | Failures by the user in the last 10 minutes                                                                                               |
| logins_60m      | Logins by the user in the last 60 minutes                                                                                                 |
| move_rarity     | Ninth value, used only by the optional location rule: how unusual it is for this user to move from the previous login's place to this one |

*B. Detectors*

The statistical detector flags a login when at least one rule fires: the hour is more than a set number of spreads from the usual hour, the device is new, the location is rarer than a threshold, or there is a burst of failures. The three thresholds were chosen on the validation days from a grid of 48 combinations and ended at hour distance 2.5, location rarity 5.0 and a burst of 3 failures in 10 minutes (validation F1 0.876).

The Isolation Forest isolates unusual points with random splits [\[5, p. 1479\]](#ref_5). It was fitted on training features with 100 trees and a sub-sample of 256 records, the defaults of scikit-learn [\[8\]](#ref_8). A login is flagged if its score is above the 0.98 quantile of the training scores, a value chosen on validation days (validation F1 0.657).



*C. Risk points and levels*

Each rule that fires adds one point, and the forest adds one more if it flags the login. One point is Low, two points Medium and three or more High. The reasons shown with an alert are generated from the rules that fired, so they are short and can be checked.

**VI. EVALUATION**

*A. Overall results*

Table V compares the detectors on the 2,796 test logins, of which 127 are injected anomalies. The rule detector reached an F1-score of 0.895. The Isolation Forest was precise (0.923) but found only 57 % of the anomalies. The Extended Isolation Forest was much better on its own (F1 0.835, recall 0.780). Combining the rules with the Isolation Forest kept the recall of the rules (0.874) with slightly lower precision (0.888), because the forest added 4 false alarms and no new true detections on these days. Combining the rules with the Extended Isolation Forest gave the best F1-score (0.896) and the best PR AUC (0.902), with 11 false alarms and 15 missed anomalies.

TABLE V

<span class="smallcaps">Results on the test days</span>

| **Detector**              | **Precision** | **Recall** | **F1** | **PR AUC** | **FP** | **FN** | **FP %** |
|---------------------------|---------------|------------|--------|------------|--------|--------|----------|
| Statistical rules         | 0.917         | 0.874      | 0.895  | 0.849      | 10     | 16     | 0.37%    |
| Isolation Forest          | 0.923         | 0.567      | 0.702  | 0.707      | 6      | 55     | 0.22%    |
| Extended Isolation Forest | 0.900         | 0.780      | 0.835  | 0.851      | 11     | 28     | 0.41%    |
| Combined (rules + IF)     | 0.888         | 0.874      | 0.881  | 0.900      | 14     | 16     | 0.52%    |
| Combined (rules + EIF)    | 0.911         | 0.882      | 0.896  | 0.902      | 11     | 15     | 0.41%    |

IF is the Isolation Forest and EIF the Extended Isolation Forest. FP is the number of normal logins flagged, FN the number of anomalies missed, and FP % the share of normal logins flagged. The risk levels and the dashboard use the combination with the Isolation Forest.


Fig. 4. (a) Precision-recall curves and (b) alerts of the combined detector by risk level, on the test days.

*B. Results by anomaly type*

Fig. 5 shows the recall for each type. The rules found all failed bursts, takeovers after a burst, new-device and combined events (recall 1.0) and 0.83 of the unusual-hour events. Location changes were the hardest: the rules found 0.32, the Isolation Forest 0.05 and the Extended Isolation Forest none, because VPN and other cities are normal for some users. The Isolation Forest found none of the new-device events, while the Extended Isolation Forest found all of them. The next subsections look at why.


Fig. 5. Recall for each anomaly type on the test days.

*E. Harmless events*

Of the harmless events in the test days, all 8 new-phone and both late-night logins were flagged by the rules, which is the price of a rule that reacts to any new device or unusual hour. None of the 11 travel logins was flagged. The risk levels help here: the harmless events were mostly in the Low and Medium levels.

*F. Risk levels*

All 62 High alerts were injected anomalies (precision 1.0). Medium alerts (13) had a precision of 0.846 and Low alerts (50) 0.76. An analyst could therefore start with the High alerts and be right every time on these days, and treat Low alerts as hints.

*G. Ten data seeds*

The first results come from one seed and one split, so the whole experiment (generate, tune, test) was repeated for ten data seeds. Table VIII shows the mean and standard deviation. The rules and the combined detectors come out on top, the Extended Isolation Forest is clearly better than the Isolation Forest (F1 0.798 ± 0.049 against 0.577 ± 0.098), and the Isolation Forest has the largest spread. The rules plus the Extended Isolation Forest were best on average (0.846 ± 0.036) and the rules alone were close (0.861 ± 0.041), so the difference between them is within the spread. A single number should not be trusted to the third decimal.

TABLE VIII

<span class="smallcaps">Ten-seed results on the test days (mean ± standard deviation)</span>

| **Detector**              | **Precision** | **Recall**    | **F1-score**  |
|---------------------------|---------------|---------------|---------------|
| Statistical rules         | 0.884 ± 0.077 | 0.845 ± 0.052 | 0.861 ± 0.041 |
| Isolation Forest          | 0.829 ± 0.137 | 0.450 ± 0.103 | 0.577 ± 0.098 |
| Extended Isolation Forest | 0.857 ± 0.083 | 0.756 ± 0.082 | 0.798 ± 0.049 |
| Combined (rules + IF)     | 0.807 ± 0.084 | 0.846 ± 0.050 | 0.824 ± 0.053 |
| Combined (rules + EIF)    | 0.842 ± 0.074 | 0.857 ± 0.055 | 0.846 ± 0.036 |

**IX. DISCUSSION**

*A. What worked*

Simple rules on well-chosen features did most of the work, which fits the finding that rules do well on attacks with clear signals [\[4, p. 23\]](#ref_4). The Isolation Forest alone was weaker, but adding its vote as one risk point gave a better ranking than the rules alone (PR AUC 0.900 against 0.849) and made the High level very reliable. The Extended Isolation Forest was a clear step up from the plain forest, and as a partner for the rules it gave the best F1-score and PR AUC, so we recommend it for a real use of this design. The feature study explains the gap: the plain forest ignores the yes-or-no new-device feature, while the extended one uses it.

*B. Privacy*

Login monitoring records when and where people work. The synthetic data contains no real person, but a real deployment would hold sensitive information. We suggest collecting only the fields that the detector needs, using coarse location categories instead of exact positions, keeping profiles only for the time they are useful, limiting access to the security team, and telling users that behavior is monitored.

*C. Fairness*

A profile-based detector can treat groups unequally. Table X shows the combined detector by user type. Day-shift, evening and night-shift users had recall of 0.89 to 0.93 and very few false alarms. Remote users were the exception: only 3 of the 9 anomalies of remote users were found (a small number, so the figure is uncertain). Their normal behavior is already spread out, so an attacker looks less unusual. In practice such users need extra protection from other controls, such as a second factor, instead of relying on the profile alone.

TABLE X

<span class="smallcaps">Combined detector by user type on the test days</span>

| **User type** | **Users** | **Normal logins** | **False alarms** | **Anomalies** | **Found** | **Recall** |
|---------------|-----------|-------------------|------------------|---------------|-----------|------------|
| day_shift     | 25        | 1205              | 3                | 46            | 41        | 0.89       |
| evening       | 15        | 686               | 0                | 60            | 56        | 0.93       |
| night_shift   | 10        | 422               | 1                | 12            | 11        | 0.92       |
| remote_mixed  | 10        | 335               | 0                | 9             | 3         | 0.33       |

**X. LIMITATIONS**

- The data is synthetic. Users keep stable habits, so false-alarm rates are probably lower than on real logs, and the results show how the method behaves, not how it would perform in production [\[1\]](#ref_1).

- The test set is small (127 anomalies in 7 days). The ten-seed table shows that results move by several points from one dataset to the next.

- Location changes and remote users are weak points. The optional move rule finds more location changes only by raising false alarms, and the Isolation Forest (but not the Extended one) does not see new-device events.

- The Extended Isolation Forest is our own implementation, checked by a test and by its results, but it has not been compared with a published implementation, and its gain may partly come from standardizing the features.

- Thresholds were tuned on 7 validation days with a small grid, and may fit those days too closely.

- Only a short training period is available for new users, so profiles of new accounts are unreliable (the cold-start problem).

- The detector does not read real network data, and we did not test against an attacker who adapts to the rules.

Future work could make the Extended Isolation Forest the default in the risk levels and the dashboard, use more context for location (for example the time of week), and test the system on a public labeled login data set.

**XI. CONCLUSION**

We built and tested a login anomaly detector that learns per-user profiles, flags unusual time, device, frequency and location patterns, and gives each alert a risk level and reasons. On unseen test days the rules reached an F1-score of 0.895 and the combined detector 0.881, and all High alerts were real. The Extended Isolation Forest was much better than the plain Isolation Forest, and with the rules it gave the best result (F1 0.896). The experiments also showed clear limits: location changes, remote users, and the small and synthetic data. The code, data, results, slides and dashboard are in the project repository, and the work covers objectives O1 to O5 of the brief.

Repository:

<span class="mark">\[paste the private GitHub repository link here\]</span>

**DISCLOSURE OF AI TOOL USE**

An AI assistant (Claude, by Anthropic) was used for learning and drafting support: drafting the code modules, the tests and the dashboard, producing the figures from our results, and drafting the text of the reports. The group ran the code and the tests, checked the results against the output files, and takes responsibility for the content.

**REFERENCES**

<span id="ref_1" class="anchor"></span>\[1\] M. Landauer, F. Skopik, G. Höld, and M. Wurzenberger, “A user and entity behavior analytics log data set for anomaly detection in cloud computing,” in Proc. 2022 IEEE Int. Conf. Big Data, 2022, doi: [10.1109/BigData55660.2022.10020672](https://doi.org/10.1109/BigData55660.2022.10020672).

<span id="ref_2" class="anchor"></span>\[2\] D. Temoshok, J. L. Fenton, Y.-Y. Choong, N. Lefkovitz, A. Regenscheid, R. Galluzzo, and J. P. Richer, “Digital identity guidelines: Authentication and authenticator management,” Nat. Inst. Standards Technol., Gaithersburg, MD, USA, NIST SP 800-63B-4, Jul. 2025, doi: [10.6028/NIST.SP.800-63B-4](https://doi.org/10.6028/NIST.SP.800-63B-4).

<span id="ref_3" class="anchor"></span>\[3\] M. Landauer, F. Skopik, M. Wurzenberger, W. Hotwagner, and A. Rauber, “Have it your way: Generating customized log datasets with a model-driven simulation testbed,” IEEE Trans. Rel., vol. 70, no. 1, pp. 402–415, Mar. 2021, doi: [10.1109/TR.2020.3031317](https://doi.org/10.1109/TR.2020.3031317).

<span id="ref_4" class="anchor"></span>\[4\] A. Komadina, I. Kovačević, B. Štengl, and S. Groš, “Comparative analysis of anomaly detection approaches in firewall logs: Integrating light-weight synthesis of security logs and artificially generated attack detection,” Sensors, vol. 24, no. 8, Art. no. 2636, Apr. 2024, doi: [10.3390/s24082636](https://doi.org/10.3390/s24082636).

<span id="ref_5" class="anchor"></span>\[5\] S. Hariri, M. Carrasco Kind, and R. J. Brunner, “Extended isolation forest,” IEEE Trans. Knowl. Data Eng., vol. 33, no. 4, pp. 1479–1489, Apr. 2021, doi: [10.1109/TKDE.2019.2947676](https://doi.org/10.1109/TKDE.2019.2947676).

<span id="ref_6" class="anchor"></span>\[6\] L. Benova and L. Hudec, “Comprehensive analysis and evaluation of anomalous user activity in web server logs,” Sensors, vol. 24, no. 3, Art. no. 746, Jan. 2024, doi: [10.3390/s24030746](https://doi.org/10.3390/s24030746).

<span id="ref_7" class="anchor"></span>\[7\] A. B. Nassif, M. A. Talib, Q. Nasir, and F. M. Dakalbab, “Machine learning for anomaly detection: A systematic review,” IEEE Access, vol. 9, pp. 78658–78700, 2021, doi: [10.1109/ACCESS.2021.3083060](https://doi.org/10.1109/ACCESS.2021.3083060).

<span id="ref_8" class="anchor"></span>\[8\] scikit-learn developers, “sklearn.ensemble.IsolationForest,” scikit-learn documentation. \[Online\]. Available: <https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html>.

<span id="ref_9" class="anchor"></span>\[9\] Streamlit Inc., “Streamlit documentation.” \[Online\]. Available: <https://docs.streamlit.io>.
