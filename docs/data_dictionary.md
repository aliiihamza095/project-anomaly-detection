# Data dictionary: data/login_data.csv

| Field | Type | Description | Values or example |
|---|---|---|---|
| login_id | text | Unique number of the record | L000001 |
| user_id | text | Fictional user | U001 to U060 |
| timestamp | datetime | Date and time of the login attempt | 2026-09-03 09:42:17 |
| device_id | text | Identifier of the device used | DEV-014-1 |
| device_type | category | Kind of device | laptop, phone, tablet |
| os | category | Operating system | Windows, macOS, Linux, Android, iOS |
| browser | category | Browser, consistent with the operating system | Chrome, Safari, Firefox, Edge, Samsung Internet |
| location_category | category | Coarse place of the login | campus, home_city, branch_office, public_wifi, vpn, other_city, foreign_unknown |
| ip_address | text | Address from documentation ranges only | 192.0.2.47 |
| round_trip_time_ms | integer | Network round-trip time in milliseconds | 21 |
| login_result | category | Outcome of the attempt | success, failure |
| failed_attempts | integer | Failed tries in the sequence up to this record | 0 for most normal logins |
| is_anomaly | integer | Evaluation label: 1 for an injected anomaly | 0 or 1 |
| anomaly_type | category | Evaluation label | none, unusual_hour, new_device, location_change, combined, failed_burst, takeover_after_burst |
| benign_event | category | Evaluation label for harmless unusual events | none, benign_travel, benign_new_phone, benign_late_night |

`data/user_ground_truth.csv` lists each user's type and devices. It is for analysis only and is never used by the detectors.
