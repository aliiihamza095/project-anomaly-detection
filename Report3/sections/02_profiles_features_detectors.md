<!-- Group 10 | Report 3 | Section III.B-C | Owner: Ali Hamza -->

**III. IMPLEMENTED MODULES (parts B and C)**

*B. Profiles and features*

A profile stores, for each user, the average login hour and its spread on a 24-hour circle, the devices used, how often each location category appears, and the usual round-trip time per location category. Only the training days are used. The eight features are the hour distance (and its z-score), a new-device flag, the rarity of the location, the failed attempts, the round-trip time compared with the location norm, the failures in the last 10 minutes, and the logins in the last 60 minutes. They follow the session characteristics that NIST lists for detecting fraud [4, Sec. 5.3, p. 57].

*C. Detectors*

The statistical detector flags a login when at least one rule fires: the hour is far from the user's usual hour, the device is new, the location is rare for the user, or there is a burst of failures. Its three thresholds are chosen on the validation days. The Isolation Forest isolates anomalies and does not model normal data [5, p. 1479]. It is fitted on the training features with 100 trees and a sub-sample of 256 records per tree, which are the defaults of the scikit-learn implementation [6]. A login is flagged when its score is above a chosen quantile of the training scores.
