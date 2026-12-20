<!-- Group 10 | Report 3 | Sections IX-XII | Owner: Tabraiz Khan -->

**IX. REPOSITORY**

The code is kept in a private GitHub repository with the instructor added as a collaborator, and its commit history shows the work of each member. Repository link: [https://github.com/aliiihamza095/project-anomaly-detection.git](https://github.com/aliiihamza095/project-anomaly-detection.git)

The repository holds the source modules, the tests, the data files, the saved results and figures, the data dictionary and a README with the run steps. The virtual environment and cache folders are left out with a .ignore file. Each member commits the modules assigned to them in the task division of Report 1, with commit messages that say what changed.

**X. CHALLENGES**

- Location changes are the weakest area. VPN use and a second city are normal for some users, so a rare-location rule and the forest both miss many location-change events.

- The Isolation Forest does not see new-device events. A single yes-or-no feature has little effect among eight features, and the forest found none of these events.

- The test set is small: 127 anomalies over 7 days, so a few records change the recall by several points. The results come from one random seed and one split.

- Thresholds were tuned on only 7 validation days with a small grid. They could fit those days too closely.

- The data is synthetic, so users keep stable habits, and false alarm rates may look lower than they would on real logs [1, Table I].

- Moving from two scripts to separate modules took time, because the same helper code had to be shared without changing the results. We checked this by comparing the generated file with the earlier one.

**XI. PLAN TO FINISH**

The final report and deliverables are due on 18 December 2026. Table IX lists the remaining work. The assignments follow the task division of Report 1.

TABLE IX

Remaining work

| **Task** | **Owner** | **Target date** |
| --- | --- | --- |
| Improve location-change detection (for example with the previous location or an impossible-travel rule) | Ali Hamza | 9 December |
| Compare the Extended Isolation Forest and test which features matter | Shoaib Haneef | 11 December |
| Repeat the evaluation with several random seeds and report the spread | Tabraiz Khan | 11 December |
| Write the response plan and the short access-control policy | Shoaib Haneef | 12 December |
| Write the privacy, fairness and limitations discussion | Tabraiz Khan | 13 December |
| Polish the dashboard and prepare the demo script | Ali Hamza | 14 December |
| Final report, README and contribution log | All members | 16 December |
| Slides and demo rehearsal | All members | 17 December |

**XII. DISCLOSURE OF AI TOOL USE**

An AI assistant (Claude, by Anthropic) was used for learning and drafting support: drafting the code modules, the tests and the dashboard, producing the figures from our results, and drafting the text of this report. The group has run the code and the tests, checked the results, and takes responsibility for them.

**REFERENCES**

[1]	M. Landauer, F. Skopik, G. Höld, and M. Wurzenberger, “A user and entity behavior analytics log data set for anomaly detection in cloud computing,” in *Proc. 2022 IEEE Int. Conf. Big Data*, 2022, doi: [10.1109/BigData55660.2022.10020672](https://doi.org/10.1109/BigData55660.2022.10020672).

[2]	A. Komadina, I. Kovačević, B. Štengl, and S. Groš, “Comparative analysis of anomaly detection approaches in firewall logs: Integrating light-weight synthesis of security logs and artificially generated attack detection,” *Sensors*, vol. 24, no. 8, Art. no. 2636, Apr. 2024, doi: [10.3390/s24082636](https://doi.org/10.3390/s24082636).

[3]	M. Landauer, F. Skopik, M. Wurzenberger, W. Hotwagner, and A. Rauber, “Have it your way: Generating customized log datasets with a model-driven simulation testbed,” *IEEE Trans. Rel.*, vol. 70, no. 1, pp. 402–415, Mar. 2021, doi: [10.1109/TR.2020.3031317](https://doi.org/10.1109/TR.2020.3031317).

[4]	D. Temoshok, J. L. Fenton, Y.-Y. Choong, N. Lefkovitz, A. Regenscheid, R. Galluzzo, and J. P. Richer, “Digital identity guidelines: Authentication and authenticator management,” Nat. Inst. Standards Technol., Gaithersburg, MD, USA, NIST SP 800-63B-4, Jul. 2025, doi: [10.6028/NIST.SP.800-63B-4](https://doi.org/10.6028/NIST.SP.800-63B-4).

[5]	S. Hariri, M. Carrasco Kind, and R. J. Brunner, “Extended isolation forest,” *IEEE Trans. **Knowl**. Data Eng.*, vol. 33, no. 4, pp. 1479–1489, Apr. 2021, doi: [10.1109/TKDE.2019.2947676](https://doi.org/10.1109/TKDE.2019.2947676).

[6]	scikit-learn developers, “sklearn.ensemble.IsolationForest,” scikit-learn documentation. [Online]. Available: [https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html)

[7]	A. B. Nassif, M. A. Talib, Q. Nasir, and F. M. Dakalbab, “Machine learning for anomaly detection: A systematic review,” *IEEE Access*, vol. 9, pp. 78658–78700, 2021, doi: [10.1109/ACCESS.2021.3083060](https://doi.org/10.1109/ACCESS.2021.3083060).

[8]	L. Benova and L. Hudec, “Comprehensive analysis and evaluation of anomalous user activity in web server logs,” *Sensors*, vol. 24, no. 3, Art. no. 746, Jan. 2024, doi: [10.3390/s24030746](https://doi.org/10.3390/s24030746).

[9]	Streamlit Inc., “Streamlit documentation.” [Online]. Available: [https://docs.streamlit.io](https://docs.streamlit.io)

2
