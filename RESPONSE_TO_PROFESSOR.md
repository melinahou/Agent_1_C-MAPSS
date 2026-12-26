
# Response to Professor — NASA C-MAPSS FD001

# Revision 6 — Response to Supervisor Comments

Οι ακόλουθες ενότητες τεκμηριώνουν αποκλειστικά τις διορθώσεις που υλοποιήθηκαν στο πλαίσιο της Revision 6 και τα αποτελέσματα της έκδοσης v2.

Οι μεταγενέστερες αλλαγές της Revision 7 τεκμηριώνονται χωριστά, μετά την ολοκλήρωση της παρούσας αναφοράς.
 
**Σημείωση για τις παραπομπές στον κώδικα:** Οι αριθμοί των τμημάτων έχουν προσαρμοστεί, όπου είναι δυνατόν, στη δομή του τελικού notebook. Ωστόσο, ορισμένες λειτουργίες της v2 έχουν αντικατασταθεί σε μεταγενέστερα κελιά. Για την ακριβή αναπαραγωγή της μεθοδολογίας της Revision 6 απαιτούνται τα αντίστοιχα αποθηκευμένα artifacts και η ιστορική έκδοση v2.

---

## 1. R6.1 — Εφαρμογή Ανώτατου Ορίου στο Remaining Useful Life (RUL Cap)

### Αρχικό Πρόβλημα

Στην αρχική υλοποίηση, ο στόχος Remaining Useful Life (RUL) υπολογιζόταν χωρίς ανώτατο όριο, φτάνοντας έως και τους 361 κύκλους.

Στα αρχικά στάδια λειτουργίας των κινητήρων, τα σήματα των αισθητήρων δεν παρουσιάζουν πάντοτε επαρκή χαρακτηριστικά υποβάθμισης, με αποτέλεσμα να είναι δύσκολη η αξιόπιστη εκτίμηση πολύ μεγάλων τιμών RUL.

Η απουσία ανώτατου ορίου δημιουργούσε ένα δυσκολότερο πρόβλημα παλινδρόμησης στις πρώιμες φάσεις λειτουργίας, όπου η υποβάθμιση δεν είναι απαραίτητα εμφανής στα σήματα των αισθητήρων.

### Διορθώσεις που Υλοποιήθηκαν

**1. Εφαρμογή Piecewise-Linear RUL Target**

- Ορίστηκε η παράμετρος `RUL_CAP = 125`.
- Ο στόχος εκπαίδευσης υπολογίζεται με ανώτατο όριο 125 κύκλων.
- Το αρχικό, μη περιορισμένο RUL διατηρείται στη στήλη `RUL_true`.
- Η συνάρτηση `add_rul_target()` εφαρμόζεται στα σύνολα development και calibration.
- **Σημεία στον κώδικα:** Τμήματα 0 και 3.1 — Global Configuration και RUL Target Construction.

**2. Εφαρμογή του Cap στο Official Test**

- Οι πραγματικές τιμές RUL του test περιορίζονται με `min(RUL, 125)`.
- Οι προβλέψεις περιορίζονται στο διάστημα `[0, 125]`.
- Τα όρια των conformal intervals περιορίζονται στο ίδιο διάστημα.
- **Σημεία στον κώδικα:** Τμήματα 9.5 και 13.1 — Conformal Intervals και Official Test Evaluation. Η αντίστοιχη αξιολόγηση της v2 βρισκόταν στο παλιό Part 11.1.

**3. Εξερευνητική Ανάλυση και Τεκμηρίωση**

- Δημιουργήθηκαν συγκριτικά διαγράμματα των αρχικών και capped RUL τιμών.
- Προστέθηκε βιβλιογραφική τεκμηρίωση για τη χρήση του piecewise-linear RUL target.
- Ενημερώθηκε το README ώστε να περιγράφει τον ορισμό του στόχου.
- **Σημεία στον κώδικα:** Τμήματα 3.1 και 3.2.1, καθώς και το Markdown πριν από το Part 3.

### Τελικό Αποτέλεσμα

Ο Agent 1 της Revision 6 εκπαιδεύεται και αξιολογείται με συνεπή ορισμό RUL, χρησιμοποιώντας ανώτατο όριο 125 κύκλων.

Οι αρχικές τιμές διατηρούνται για ανάλυση, ενώ οι τελικές προβλέψεις και τα διαστήματα αβεβαιότητας παραμένουν εντός του καθορισμένου εύρους.

Η επίδραση του RUL cap στην απόδοση δεν απομονώθηκε πειραματικά από τις υπόλοιπες μεθοδολογικές αλλαγές στο πλαίσιο της Revision 6.

---

## 2. R6.2 — Βελτίωση των Conformal Prediction Intervals

### Αρχικό Πρόβλημα

Στην αρχική υλοποίηση, το conformal calibration βασιζόταν στο μέγιστο σφάλμα πρόβλεψης κατά τη διάρκεια ζωής κάθε calibration κινητήρα.

Η προσέγγιση αυτή οδηγούσε σε ιδιαίτερα συντηρητικά διαστήματα αβεβαιότητας, καθώς τα μεγάλα σφάλματα των αρχικών κύκλων επηρέαζαν δυσανάλογα το conformal quantile.

Συγκεκριμένα, η προηγούμενη υλοποίηση παρουσίαζε:

- Conformal quantile περίπου 120 κύκλων.
- Εμπειρική κάλυψη 100%.
- Μέσο πλάτος διαστήματος περίπου 198 κύκλων.

Παρά την υψηλή κάλυψη, τα διαστήματα ήταν υπερβολικά μεγάλα ώστε να παρέχουν χρήσιμη πληροφορία για την κατάσταση του κινητήρα.

### Διορθώσεις που Υλοποιήθηκαν

**1. Επιλογή Ενός Endpoint ανά Calibration Κινητήρα**

- Δημιουργήθηκε η συνάρτηση `sample_endpoints()`.
- Επιλέγεται ένα τυχαίο επιλέξιμο σημείο πρόβλεψης ανά calibration κινητήρα.
- Δεν χρησιμοποιείται πλέον το μέγιστο σφάλμα ολόκληρης της χρονοσειράς.
- Δημιουργούνται 20 calibration scores, ένα ανά ανεξάρτητο κινητήρα.
- **Σημεία στον κώδικα:** Τμήματα 4.5 και 9.4 — Test-Like Endpoint Sampling και Normalized Calibration Scores.

**2. Υλοποίηση Normalized Split Conformal Prediction**

- Δημιουργήθηκε συνάρτηση εκτίμησης της δυσκολίας πρόβλεψης `fit_difficulty()`.
- Η δυσκολία υπολογίζεται από out-of-fold predictions του development set.
- Χρησιμοποιούνται πέντε περιοχές προβλεπόμενου RUL.
- Για κάθε περιοχή εκτιμάται το μέσο απόλυτο σφάλμα, το οποίο χρησιμοποιείται ως κλίμακα αβεβαιότητας `sigma`.
- Τα calibration scores υπολογίζονται ως:

  `score = |Actual RUL - Predicted RUL| / sigma(Predicted RUL)`

- Η uncertainty scale της v2 είναι σταθερή μέσα σε κάθε predicted-RUL bin.
- **Σημεία στον κώδικα:** Τμήματα 9.1 και 9.2 — Development Predictions και Difficulty Function Estimation.
- **Διευκρίνιση:** Το σημερινό Τμήμα 9.2 έχει μεταγενέστερη υλοποίηση. Η παραπάνω περιγραφή αφορά την ιστορική v2 difficulty function.

**3. Επαναϋπολογισμός Conformal Quantile και Intervals**

- Ορίστηκε ονομαστική κάλυψη 90%.
- Για 20 calibration scores εφαρμόστηκε η finite-sample quantile rank, δηλαδή 19/20.
- Υπολογίστηκε `qhat = 2.6452`.
- Τα διαστήματα προσαρμόζονται στη δυσκολία κάθε πρόβλεψης και περιορίζονται στο `[0, 125]`.
- **Σημείο στον κώδικα:** Τμήμα 9.5 — Conformal Quantile & Interval Construction.
- **Διευκρίνιση:** Η αριθμητική τιμή του qhat αφορά τα αποθηκευμένα αποτελέσματα της v2, όχι τη νεότερη υλοποίηση του τμήματος.

**4. Αξιολόγηση Ανά Περιοχή RUL**

- Υλοποιήθηκε η συνάρτηση `coverage_by_band()`.
- Υπολογίζονται PICP και MPIW ανά περιοχή RUL: 0–25, 25–50, 50–75, 75–100 και 100–125 κύκλοι.
- Αξιολογείται ξεχωριστά η κρίσιμη περιοχή `RUL < 50`.
- Δημιουργήθηκαν αντίστοιχες επιστημονικές απεικονίσεις.
- Προστέθηκε βιβλιογραφική αναφορά στους Moccardi et al. (2025).
- **Σημεία στον κώδικα:** Τμήματα 9.6, 13.1 και 14.3 — Coverage Metrics, Official Test Evaluation και Coverage Visualization.

### Τελικό Αποτέλεσμα

Η υλοποίηση της Revision 6 πέτυχε στο official FD001 test set:

| Μετρική | Αποτέλεσμα |
|---|---:|
| Nominal Coverage | 90% |
| Test PICP | 97% |
| Test MPIW | 51.5507 κύκλοι |
| Critical Region (`RUL < 50`) | 30 κινητήρες |
| Critical Region PICP | 100% |
| Critical Region MPIW | 31.6068 κύκλοι |

Τα νέα διαστήματα ήταν σημαντικά στενότερα από την αρχική υλοποίηση, διατηρώντας υψηλή εμπειρική κάλυψη.

Η θεωρητική εγγύηση αφορά την οριακή κάλυψη υπό την υπόθεση exchangeability και όχι ξεχωριστή εγγύηση για κάθε περιοχή RUL.

Η υλοποίηση CV+/jackknife+ δεν πραγματοποιήθηκε στο πλαίσιο της Revision 6.

Τα calibration endpoints επιλέγονται τυχαία από τις διαθέσιμες χρονοσειρές, ενώ η επίσημη αξιολόγηση χρησιμοποιεί το τελευταίο διαθέσιμο παράθυρο κάθε test κινητήρα.

Επομένως, η αντιστοιχία μεταξύ των δύο κατανομών δεν έχει επαληθευτεί πλήρως και η θεωρητική εγγύηση κάλυψης εξαρτάται από την υπόθεση exchangeability.

---

## 3. R6.3 — Διαχωρισμός Αρμοδιοτήτων Agent 1 και Agent 3

### Αρχικό Πρόβλημα

Στην προηγούμενη υλοποίηση, ο Agent 1 περιλάμβανε λειτουργίες που αφορούσαν την οικονομική βελτιστοποίηση της συντήρησης.

Συγκεκριμένα, το παλιό Part 10 περιλάμβανε:

- Maintenance cost parameters.
- Safety-margin optimization.
- Maintenance scheduling decisions.
- Maintenance cycle και delay calculations.
- Cost-based policy comparisons.

Αντίστοιχες λειτουργίες υπήρχαν και στο standalone deployment.

Οι λειτουργίες αυτές ανήκουν στον Agent 3, ο οποίος είναι υπεύθυνος για τη λήψη αποφάσεων συντήρησης βάσει κόστους.

### Διορθώσεις που Υλοποιήθηκαν

**1. Αφαίρεση της Cost Optimization από τον Agent 1**

- Αφαιρέθηκαν από το ενεργό notebook τα τμήματα οικονομικής βελτιστοποίησης.
- Καταργήθηκαν οι cost-based maintenance decisions από την αξιολόγηση του Agent 1.
- Ο Agent 1 περιορίζεται στην εκτίμηση RUL, στην αβεβαιότητα πρόβλεψης και στην ενεργοποίηση προειδοποιήσεων.
- **Σημεία στον κώδικα:** Part 10 — Agent 1 Output Contract και Part 13 στο αρχικό notebook της Revision 6 — Standalone Deployment. Στο τελικό notebook, το deployment έχει μετακινηθεί στο Part 11.

**2. Υλοποίηση Σταθερών Escalation Rules**

- Ορίστηκε `WARNING_HORIZON = 50`.
- Ορίστηκε `MAX_WIDTH = 60`.
- Το `escalate` ενεργοποιείται όταν το κάτω όριο RUL είναι μικρότερο ή ίσο των 50 κύκλων ή όταν το πλάτος διαστήματος υπερβαίνει τους 60 κύκλους.
- Τα thresholds είναι προκαθορισμένα και δεν προκύπτουν από αναζήτηση ελάχιστου κόστους.
- **Σημείο στον κώδικα:** Τμήμα 10.1 — Agent 1 Escalation Logic της v2.
- **Διευκρίνιση:** Οι συγκεκριμένοι κανόνες αποτελούν την ιστορική υλοποίηση της Revision 6 και δεν ταυτίζονται με τον σημερινό κώδικα του Τμήματος 10.1.

**3. Δημιουργία Τυποποιημένου Agent 1 Output**

- Δημιουργήθηκε η συνάρτηση `agent1_output()`.
- Το τελικό output περιλαμβάνει τα πεδία:

  `agent`, `unit`, `cycle`, `rul`, `lower`, `upper`, `coverage`, `escalate`, `reason`.

- **Σημεία στον κώδικα:** Τμήματα 10.1 και 10.2 — Output Contract και Verification.

**4. Ενημέρωση του Standalone Deployment**

- Το `predict.py` επιστρέφει το output του Agent 1.
- Τα `reference_cases.json` ενημερώθηκαν σύμφωνα με τη λειτουργία της v2.
- Τα `test_agent.py` και οι αυτοματοποιημένοι έλεγχοι επαληθεύουν το output contract.
- Αφαιρέθηκε η εξάρτηση του Agent 1 από cost-based policy files.
- **Σημεία στον κώδικα:** Ιστορικά Τμήματα 13.1–13.3 και 14.1–14.3. Στο τελικό notebook τα αντίστοιχα Parts έχουν μετακινηθεί στα 11 και 12.

### Τελικό Αποτέλεσμα

Ο Agent 1 της Revision 6 λειτουργούσε αποκλειστικά ως σύστημα πρόβλεψης RUL και ποσοτικοποίησης αβεβαιότητας, παρέχοντας ένα τυποποιημένο output για την επικοινωνία με τους επόμενους agents.

Στο official FD001 test της v2, 71 από τους 100 κινητήρες ενεργοποίησαν τις προκαθορισμένες συνθήκες escalation.

Η οικονομική βελτιστοποίηση αποτελεί ξεχωριστή ευθύνη του Agent 3.

Ο παλιός κώδικας cost optimization απομακρύνθηκε από το ενεργό Agent 1 notebook. Η αποθήκευσή του ως ξεχωριστό αρχείο Agent 3 δεν είχε επιβεβαιωθεί στο πλαίσιο της Revision 6.

---

## 4. R6.4 — Αξιόπιστη Επιλογή Μοντέλου μέσω Engine-Level Cross-Validation

### Αρχικό Πρόβλημα

Η αρχική επιλογή μοντέλου βασιζόταν σε περιορισμένο αριθμό validation endpoints.

Η αξιολόγηση σε ένα μόνο σημείο ανά validation κινητήρα και η χρήση ενός μόνο random seed για τα Deep Learning μοντέλα δεν επέτρεπαν επαρκή εκτίμηση της σταθερότητας των αποτελεσμάτων.

Οι μικρές διαφορές μεταξύ υποψήφιων μοντέλων μπορούσαν επομένως να επηρεαστούν από την τυχαία επιλογή validation δεδομένων και την αρχικοποίηση των νευρωνικών δικτύων.

### Διορθώσεις που Υλοποιήθηκαν

**1. Δημιουργία Ενιαίου Development Pool**

- Συνδυάστηκαν τα αρχικά training και validation subsets.
- Δημιουργήθηκε development pool 80 κινητήρων.
- Οι 20 calibration κινητήρες παρέμειναν ανεξάρτητοι.
- **Σημείο στον κώδικα:** Τμήμα 2.2 — Cross-Validation Development Pool.

**2. Εφαρμογή GroupKFold Cross-Validation**

- Υλοποιήθηκε πενταπλό GroupKFold με βάση το `Unit`.
- Κάθε fold χρησιμοποιεί 64 κινητήρες για training και 16 για evaluation.
- Η προσαρμογή του scaler πραγματοποιείται αποκλειστικά στα training δεδομένα κάθε fold.
- **Σημεία στον κώδικα:** Τμήματα 4.6 και 4.7 — Fold-Specific Preprocessing και GroupKFold Validation.

**3. Αξιολόγηση σε Πολλαπλά Endpoints**

- Επιλέγονται 10 endpoints ανά validation κινητήρα.
- Κάθε fold περιλαμβάνει 160 evaluation endpoints.
- Συνολικά χρησιμοποιούνται 800 endpoints ανά πενταπλή αξιολόγηση υποψήφιου μοντέλου.
- Τα ίδια endpoints χρησιμοποιούνται για συγκρίσιμη αξιολόγηση των υποψήφιων μοντέλων.
- **Σημεία στον κώδικα:** Τμήματα 4.5, 5.3 και 6.6 — Test-Like Endpoint Sampling, Baseline CV και Deep Learning CV.

**4. Αξιολόγηση Deep Learning με Πολλαπλά Seeds**

- Τα LSTM και CNN αξιολογούνται με τρία random seeds.
- Χρησιμοποιείται εσωτερικό engine-level validation subset για early stopping.
- Οι 16 κινητήρες του outer validation fold δεν χρησιμοποιούνται για την επιλογή epoch.
- Υπολογίζονται mean και standard deviation των αποτελεσμάτων.
- **Σημεία στον κώδικα:** Τμήματα 6.1–6.8 — Deep Learning Training, Cross-Validation και Seed Stability Analysis.

**5. Hyperparameter Optimization και Model Selection**

- Πραγματοποιήθηκε hyperparameter search για τα ML και DL μοντέλα.
- Υπολογίστηκαν μέση επίδοση και διακύμανση ανά υποψήφια διαμόρφωση.
- Εφαρμόστηκε κανόνας επιλογής μίας τυπικής απόκλισης.
- Μεταξύ των επιλέξιμων υποψηφίων προτιμάται το μοντέλο χαμηλότερης προκαθορισμένης πολυπλοκότητας.
- **Σημεία στον κώδικα:** Τμήματα 7.1–7.5 και 8.1 — Hyperparameter Optimization και Final Model Selection.

**6. Τελικό Refit και Model Freezing**

- Επιλέχθηκε XGBoost με `max_depth=4` και `n_estimators=300`.
- Το τελικό μοντέλο εκπαιδεύτηκε ξανά σε όλους τους 80 development κινητήρες.
- Αποθηκεύτηκαν το μοντέλο, ο scaler και τα metadata.
- Πραγματοποιήθηκε έλεγχος ακεραιότητας με SHA-256.
- **Σημεία στον κώδικα:** Τμήματα 8.2, 8.3 και 8.4 — Final Refit Preprocessing, Final Model Refit και Model Serialization.

### Τελικό Αποτέλεσμα

Η επιλογή μοντέλου της Revision 6 βασίστηκε σε engine-disjoint cross-validation αντί για περιορισμένο validation sample.

| Μετρική | Αποτέλεσμα |
|---|---:|
| Selected Model | XGBoost |
| Selected Hyperparameters | `max_depth=4`, `n_estimators=300` |
| Mean CV RMSE | 15.7735 κύκλοι |
| CV RMSE Sample Standard Deviation (updated in R8.3) | 1.7203 κύκλοι |
| Official Test RMSE | 13.0484 κύκλοι |

Η τελική XGBoost διαμόρφωση δεν απαιτεί neural-network early stopping κατά το refit.

**Μεθοδολογική διευκρίνιση:**

Η προσαρμογή του StandardScaler πραγματοποιείται αποκλειστικά στα training δεδομένα κάθε fold.

Ωστόσο, η τελική επιλογή χαρακτηριστικών καθορίστηκε πριν από το GroupKFold, χρησιμοποιώντας την αρχική εξερευνητική ανάλυση και το αρχικό training subset των 60 κινητήρων.

Κατά συνέπεια, η διαδικασία feature selection δεν είναι πλήρως nested στο cross-validation και αποτελεί μεθοδολογικό περιορισμό της αξιολόγησης.

---

## 5. R6.5 — Feature Selection, Scientific Artifacts και Documentation

### Αρχικό Πρόβλημα

Η αρχική υλοποίηση διατηρούσε ορισμένα χαρακτηριστικά με περιορισμένη πληροφοριακή αξία στο FD001.

Επιπλέον, ζητήθηκε η βελτίωση της παρουσίασης των πειραματικών αποτελεσμάτων και η συνέπεια μεταξύ notebook, README και εξαγόμενων αρχείων.

### Διορθώσεις που Υλοποιήθηκαν

**1. Αφαίρεση Low-Information Features**

- Εξετάστηκαν οι συσχετίσεις των χαρακτηριστικών με το RUL.
- Διαπιστώθηκε σχεδόν μηδενική συσχέτιση για τα `Op_Setting_1` και `Op_Setting_2`.
- Το `Sensor_6` παρουσίαζε μόνο δύο μοναδικές τιμές.
- Τα τρία χαρακτηριστικά εξαιρέθηκαν από το τελικό feature set.
- **Σημεία στον κώδικα:** Τμήματα 3.2.2, 3.2.4 και 4.1 — Sensor Variability, Feature Correlation και Feature Selection.

**2. Ορισμός Τελικού Feature Set**

- Εξαιρέθηκαν επτά σταθερά χαρακτηριστικά.
- Εξαιρέθηκαν επιπλέον τα τρία χαρακτηριστικά περιορισμένης πληροφοριακής αξίας.
- Ο τελικός αριθμός εισόδων μειώθηκε από 24 σε 14.
- Το ίδιο feature set χρησιμοποιείται σε training, calibration, testing και deployment.
- **Σημεία στον κώδικα:** Τμήματα 4.1–4.4 — Feature Selection, Scaling και Sequence Generation. Το deployment της ιστορικής v2 βρισκόταν στο Part 13.

**3. Βελτίωση Scientific Visualizations**

- Δημιουργήθηκαν διαγράμματα σύγκρισης μοντέλων.
- Δημιουργήθηκαν διαγράμματα RUL predictions και conformal intervals.
- Παρουσιάστηκαν PICP και MPIW ανά RUL band.
- Οι επιστημονικές απεικονίσεις αποθηκεύονται σε PDF, SVG και high-resolution PNG.
- **Σημεία στον κώδικα:** Τμήματα 5.5, 6.10, 7.5 και 14.1–14.3 στο τελικό notebook. Οι ιστορικές v2 visualizations βρίσκονταν στα Τμήματα 12.1–12.3.

**4. Ενημέρωση Notebook Documentation**

- Διορθώθηκε η εισαγωγική περιγραφή του notebook ώστε να ανταποκρίνεται στην υλοποίηση της Revision 6.
- Ενημερώθηκαν οι επιστημονικοί περιορισμοί.
- Το README αναθεωρήθηκε ώστε να περιγράφει το conformal framework της v2, τα πραγματικά αποτελέσματα και τον διαχωρισμό Agent 1 / Agent 3.
- **Σημεία στον κώδικα:** Εισαγωγικό Markdown, Part 16 και `README.md`.

**5. Εξαγωγή Πειραματικών Αποτελεσμάτων**

- Δημιουργήθηκε ο φάκελος `cmapss_results_v2`.
- Περιλαμβάνει αποτελέσματα cross-validation, official test, frozen artifacts και figures.
- Δημιουργήθηκε αντίστοιχο ZIP για μεταφορά και δημοσίευση.
- **Σημεία στον κώδικα:** Τμήματα 15.1 και 15.2 — Results Export και Archive Creation.
- **Διευκρίνιση ονοματολογίας:** Η ορθή γραφή είναι `cmapss`. Η ιστορική έκδοση v2 διατηρείται χωριστά από τις μεταγενέστερες εξαγωγές.

### Τελικό Αποτέλεσμα

Ο Agent 1 της Revision 6 χρησιμοποιεί 14 επιλεγμένα χαρακτηριστικά και παράγει οργανωμένα επιστημονικά αποτελέσματα, κατάλληλα για ανασκόπηση χωρίς επανεκτέλεση ολόκληρου του notebook.

Τα αντίστοιχα αποτελέσματα και artifacts της v2 διατηρούνται ως ιστορικό της ανάπτυξης.

---

## 6. R6.6 — Διαφανής Χρήση του Official Test Set

### Αρχικό Πρόβλημα

Το επίσημο FD001 test set είχε χρησιμοποιηθεί στην αξιολόγηση της προηγούμενης έκδοσης του Agent 1.

Επομένως, το test set δεν μπορούσε να θεωρηθεί πλήρως ανεξάρτητο από ολόκληρη την ιστορική διαδικασία ανάπτυξης της διπλωματικής.

Απαιτήθηκε σαφής καταγραφή της προηγούμενης αξιολόγησης και πειθαρχημένη χρήση του test μετά τις μεθοδολογικές αλλαγές.

### Διορθώσεις που Υλοποιήθηκαν

**1. Διαχωρισμός Αρχικής και Τελικής Υλοποίησης**

- Η προηγούμενη έκδοση καταγράφεται ως v1.
- Η Revision 6 καταγράφεται ως v2.
- Η v2 περιλαμβάνει capped RUL, normalized conformal calibration και engine-level cross-validation.
- Οι αλλαγές βασίστηκαν στις μεθοδολογικές παρατηρήσεις και στη βιβλιογραφία.
- **Σημεία στον κώδικα:** Εισαγωγικό Markdown και Parts 3–9.

**2. Model Freezing πριν από το Official Test**

- Ο τελικός XGBoost regressor εκπαιδεύτηκε χρησιμοποιώντας τους 80 development κινητήρες.
- Το μοντέλο και ο scaler αποθηκεύτηκαν πριν από το conformal calibration.
- Δημιουργήθηκαν SHA-256 hashes για τον έλεγχο ακεραιότητας.
- **Σημείο στον κώδικα:** Τμήμα 8.4 — Final Model Serialization & Integrity Hash.

**3. Ανεξάρτητο Conformal Calibration**

- Οι 20 calibration κινητήρες χρησιμοποιήθηκαν μετά την επιλογή και αποθήκευση του τελικού μοντέλου.
- Υπολογίστηκε το conformal quantile της v2 χωρίς χρήση των official test labels.
- Αποθηκεύτηκαν τα conformal configuration artifacts.
- **Σημεία στον κώδικα:** Τμήματα 9.3–9.7 της ιστορικής v2 — Calibration και Conformal Serialization.

**4. Τελική Αξιολόγηση και Στατιστική Ανάλυση**

- Η v2 αξιολογήθηκε στο official test μετά το model freezing και το calibration.
- Υπολογίστηκαν regression και conformal metrics.
- Πραγματοποιήθηκε engine-level bootstrap με 2.000 επαναδειγματοληψίες.
- Δεν πραγματοποιήθηκε επιπλέον hyperparameter tuning με βάση τα αποτελέσματα της v2 test evaluation.
- **Σημεία στον κώδικα:** Ιστορικά Τμήματα 11.1 και 11.2. Στο τελικό notebook η επίσημη αξιολόγηση έχει μετακινηθεί στα Τμήματα 13.1 και 13.2.

**5. Τεκμηρίωση του Περιορισμού**

- Η προηγούμενη χρήση του official test καταγράφεται ρητά στους επιστημονικούς περιορισμούς.
- Δεν παρουσιάζεται η τελική αξιολόγηση της v2 ως πλήρως ανεπηρέαστη από την προηγούμενη ανάπτυξη.
- **Σημεία στον κώδικα:** Εισαγωγικό Markdown, Part 16 και README.

### Τελικό Αποτέλεσμα

Η υλοποίηση της Revision 6 αξιολογήθηκε με παγωμένο μοντέλο και conformal configuration, χωρίς μεταγενέστερη ρύθμιση βάσει των αποτελεσμάτων του official test.

Η προηγούμενη χρήση του test set αναγνωρίζεται ως μεθοδολογικός περιορισμός και αναφέρεται διαφανώς.

Μετά την official test evaluation της v2 πραγματοποιήθηκε αποκλειστικά ενημέρωση της ονοματολογίας ορισμένων metadata fields και επανυπολογισμός των αντίστοιχων integrity hashes.

Δεν τροποποιήθηκαν το εκπαιδευμένο μοντέλο, ο scaler, η conformal difficulty function, το qhat ή οι υπολογισμένες προβλέψεις της v2.

---

## 7. Τελική Επαλήθευση του Standalone Deployment

### Αρχικό Πρόβλημα

Η λειτουργία του Agent 1 μέσα στο training notebook δεν αποτελεί από μόνη της επαρκή επαλήθευση της δυνατότητας ανεξάρτητης εκτέλεσης.

Απαιτήθηκε έλεγχος ότι το αποθηκευμένο μοντέλο, ο scaler, οι conformal παράμετροι και οι escalation rules μπορούν να χρησιμοποιηθούν από standalone deployment package χωρίς επανεκτέλεση του training pipeline.

### Διορθώσεις που Υλοποιήθηκαν

**1. Automated Regression Testing**

- Υλοποιήθηκαν reference predictions και αυτοματοποιημένοι έλεγχοι.
- Εξετάστηκαν η ορθότητα προβλέψεων, η εγκυρότητα εισόδων, τα conformal intervals και οι escalation conditions.
- Ελέγχθηκε η συνέπεια του Agent 1 output contract.
- **Σημεία στον κώδικα:** Ιστορικά Τμήματα 14.1–14.3 της Revision 6 — Reference Cases και Regression Testing. Στο τελικό notebook το testing βρίσκεται στο Part 12.

**2. Standalone ZIP Verification**

- Αποσυμπιέστηκε το deployment ZIP σε προσωρινό ανεξάρτητο φάκελο.
- Εκτελέστηκε το `test_agent.py`.
- Εκτελέστηκε το `predict.py` χρησιμοποιώντας reference input CSV.
- Η παραγόμενη πρόβλεψη συγκρίθηκε με τις αποθηκευμένες αναμενόμενες τιμές.
- **Σημείο στον κώδικα:** Part 17 — Final Standalone Package Verification, όπως είχε υλοποιηθεί για τη v2.

**3. Verification of Frozen Artifacts**

- Ελέγχθηκε η ακεραιότητα των αποθηκευμένων μοντέλων και configuration files.
- Επιβεβαιώθηκε η συνέπεια των reference predictions.
- Επιβεβαιώθηκε η λειτουργία του package χωρίς το training notebook.
- **Σημεία στον κώδικα:** Τμήματα 8.4, 13–14 και 17 της ιστορικής Revision 6.

### Τελικό Αποτέλεσμα

Οι έλεγχοι του deployment package της Revision 6 ολοκληρώθηκαν επιτυχώς:

| Έλεγχος | Αποτέλεσμα |
|---|---|
| ZIP Extraction | PASSED |
| Automated Tests | PASSED |
| Standalone Prediction | PASSED |
| Reference Comparison | PASSED |
| Artifact Integrity | PASSED |

Το deployment package της v2 λειτουργούσε ανεξάρτητα από το training notebook στο περιβάλλον Python όπου πραγματοποιήθηκαν οι έλεγχοι.

Η πλήρης εγκατάσταση και επαλήθευση σε νέο, καθαρό Python environment δεν αποτελούσε ολοκληρωμένο αποτέλεσμα της Revision 6.

---

# End of Revision 6


---

# Revision 7 — Agent 1 Improvements and Final v3 Evaluation

## 8. R7.1 — Input-Dependent Uncertainty και Βελτίωση του Escalation Mechanism

### Αρχικό Πρόβλημα

Στην υλοποίηση της Revision 6, ο μηχανισμός αβεβαιότητας εξαρτιόταν αποκλειστικά από την προβλεπόμενη τιμή Remaining Useful Life (RUL).

Συγκεκριμένα, η difficulty function `sigma(RUL_prediction)` υπολογιζόταν από πέντε περιοχές προβλεπόμενου RUL.

Επομένως, δύο κινητήρες με παρόμοια RUL prediction μπορούσαν να λάβουν την ίδια εκτίμηση αβεβαιότητας, ακόμη και αν οι μετρήσεις των αισθητήρων τους παρουσίαζαν διαφορετική συμπεριφορά.

Το πρόβλημα επηρέαζε και τον escalation mechanism.

Η Revision 6 χρησιμοποιούσε δύο συνθήκες ενεργοποίησης:

- `lower_bound_below_warning_horizon`, όταν το κάτω όριο του prediction interval ήταν μικρότερο ή ίσο των 50 κύκλων.
- `wide_prediction_interval`, όταν το πλάτος του διαστήματος ξεπερνούσε τους 60 κύκλους.

Η δεύτερη συνθήκη δεν παρείχε ουσιαστικά ανεξάρτητη πληροφορία, επειδή το πλάτος εξαρτιόταν μόνο από την προβλεπόμενη τιμή RUL.

Στο official FD001 test της v2, ο μηχανισμός ενεργοποιούσε escalation για 71 από τους 100 κινητήρες.

Παρότι και οι 30 κρίσιμοι κινητήρες είχαν εντοπιστεί, το υψηλό ποσοστό προειδοποιήσεων περιόριζε την πρακτική χρησιμότητα του μηχανισμού.

### Διορθώσεις που Υλοποιήθηκαν

**1. Εκπαίδευση Πέντε Fold Models της Επιλεγμένης XGBoost Configuration**

- Διατηρήθηκε η τελική επιλεγμένη διαμόρφωση XGBoost.
- Χρησιμοποιήθηκαν τα πέντε GroupKFold splits του development set.
- Εκπαιδεύτηκε ένα XGBoost model για κάθε fold.
- Κάθε fold model χρησιμοποιεί τον αντίστοιχο fold-specific StandardScaler.
- Τα πέντε μοντέλα αποθηκεύτηκαν ξεχωριστά και ελέγχθηκε η δυνατότητα επαναφόρτωσής τους.
- Τα fold models χρησιμοποιούνται για την εκτίμηση αβεβαιότητας και δεν αντικαθιστούν το τελικό refitted XGBoost model.
- **Σημείο στον κώδικα:** Τμήμα 8.3.2 — Five Fold Models.

**2. Υπολογισμός Model Disagreement**

- Για κάθε input window υπολογίζονται πέντε RUL predictions, μία από κάθε fold model.
- Υπολογίζεται η sample standard deviation των πέντε προβλέψεων.
- Η διαφωνία των μοντέλων χρησιμοποιείται ως πρόσθετη εκτίμηση αβεβαιότητας.
- Η διαδικασία δεν απαιτεί πραγματικές τιμές RUL κατά την πρόβλεψη.
- **Σημεία στον κώδικα:** Τμήματα 8.3.2 και 9.3 — Fold Models και Calibration Model Disagreement.

**3. Δημιουργία Input-Dependent Uncertainty Scale**

- Η νέα uncertainty scale συνδυάζει τη smooth difficulty function και το model disagreement.
- Η συνολική αβεβαιότητα υπολογίζεται ως:

  `sigma(x) = smooth_sigma(RUL_prediction) + fold_disagreement(x)`

- Η αβεβαιότητα εξαρτάται πλέον από τη συγκεκριμένη είσοδο και όχι αποκλειστικά από την προβλεπόμενη τιμή RUL.
- Η νέα uncertainty scale χρησιμοποιείται στον υπολογισμό των conformal prediction intervals.
- **Σημεία στον κώδικα:** Τμήματα 9.2, 9.3 και 9.5 — Smooth Difficulty, Model Disagreement και Conformal Intervals.

**4. Αντικατάσταση του Wide Interval Rule με High Uncertainty**

- Καταργήθηκε η ενεργή συνθήκη `wide_prediction_interval`.
- Εισήχθη η νέα escalation reason:

  `high_uncertainty`

- Ορίζεται το `SPREAD_LIMIT` ως το 90ό εκατοστημόριο των model-disagreement τιμών.
- Το threshold υπολογίζεται χρησιμοποιώντας όλα τα calibration input windows.
- Δεν χρησιμοποιούνται οι πραγματικές RUL τιμές για τον καθορισμό του threshold.
- Η τελική τιμή είναι:

  `SPREAD_LIMIT = 5.3759`

- Το `high_uncertainty` ενεργοποιείται όταν το model disagreement ξεπερνά το προκαθορισμένο όριο.
- **Σημεία στον κώδικα:** Τμήματα 9.6.2 και 10.1 — Escalation & Alarm Quality και Agent 1 Output Contract.

**5. Διατήρηση του Warning Horizon**

- Διατηρήθηκε η παράμετρος:

  `WARNING_HORIZON = 50`

- Η πρώτη συνθήκη escalation παραμένει η ενεργοποίηση όταν το κάτω conformal bound είναι μικρότερο ή ίσο των 50 κύκλων.
- Η τελική λογική escalation αποτελείται από δύο ανεξάρτητες συνθήκες:

  `lower <= WARNING_HORIZON`

  ή

  `spread > SPREAD_LIMIT`

- Τα thresholds δεν βελτιστοποιήθηκαν με βάση οικονομικό κόστος ή official test αποτελέσματα.
- **Σημεία στον κώδικα:** Τμήματα 10.1 και 10.3 — Agent 1 Output Contract και Configuration Freeze.

**6. Αξιολόγηση της Ποιότητας των Προειδοποιήσεων**

- Υπολογίστηκαν precision και recall.
- Υπολογίστηκε ο αριθμός κρίσιμων κινητήρων που δεν ενεργοποιούν escalation.
- Η αξιολόγηση πραγματοποιήθηκε στα 20 επιλεγμένα calibration endpoints.
- Πραγματοποιήθηκε επιπλέον διαγνωστική αξιολόγηση σε όλα τα calibration windows.
- Τα αποτελέσματα χρησιμοποιήθηκαν αποκλειστικά για αναφορά και όχι για βελτιστοποίηση των thresholds.
- **Σημείο στον κώδικα:** Τμήμα 9.6.2 — Escalation & Alarm Quality.

**7. Ενημέρωση του Agent 1 Output Contract και Standalone Deployment**

- Το output contract διατηρήθηκε χωρίς αλλαγές στα βασικά πεδία.
- Η παλιά reason `wide_prediction_interval` αντικαταστάθηκε από τη νέα `high_uncertainty`.
- Ενημερώθηκε το `predict.py`.
- Ενημερώθηκαν τα `reference_cases.json` και `test_agent.py`.
- Προστέθηκαν τα πέντε fold models στο standalone deployment package.
- Εκτελέστηκαν synthetic tests για τις νέες escalation conditions.
- **Σημεία στον κώδικα:** Τμήματα 10.1–10.3, 11.1–11.3 και 12.1–12.4 — Output Contract, Deployment και Regression Testing.

### Τελικό Αποτέλεσμα

Η calibration διαδικασία έδωσε:

| Μετρική | Αποτέλεσμα |
|---|---:|
| Calibration engines | 20 |
| Calibration windows | 3,545 |
| Fold models | 5 |
| Mean disagreement | 3.0686 κύκλοι |
| Median disagreement | 2.8559 κύκλοι |
| Maximum disagreement | 10.4067 κύκλοι |
| Spread threshold | 5.3759 κύκλοι |
| High-uncertainty frequency | 10.01% |

Στα 20 επιλεγμένα calibration endpoints:

| Μετρική | Αποτέλεσμα |
|---|---:|
| Critical engines | 8 |
| Escalated engines | 12 |
| Precision | 66.67% |
| Recall | 100% |
| Missed critical engines | 0 |

Στο σύνολο των 3,545 calibration windows, η combined escalation rule παρουσίασε:

| Μετρική | Αποτέλεσμα |
|---|---:|
| Critical windows | 1,000 |
| Escalation windows | 1,849 |
| Precision | 53.76% |
| Recall | 99.4% |
| Missed critical windows | 6 |

Η αξιολόγηση όλων των windows είναι συμπληρωματική, καθώς οι παρατηρήσεις του ίδιου κινητήρα δεν είναι στατιστικά ανεξάρτητες.

Στο official FD001 test:

| Μετρική | v2 | v3 |
|---|---:|---:|
| Escalated engines | 71 | 49 |
| Escalation rate | 71% | 49% |
| Critical engines | 30 | 30 |
| Missed critical engines | 0 | 0 |

Η νέα υλοποίηση μειώνει το ποσοστό escalation κατά 22 ποσοστιαίες μονάδες, χωρίς να χάνει κάποιον από τους 30 κρίσιμους κινητήρες του official test.

Η αλλαγή αυτή αποτελεί παρατηρούμενη βελτίωση της επιλεκτικότητας των προειδοποιήσεων στο FD001 test και όχι γενική εγγύηση μηδενικών missed alarms.

Η combined escalation rule δεν πρόσθεσε νέες προειδοποιήσεις στα 20 επιλεγμένα calibration endpoints, όπου και οι δύο κανόνες πέτυχαν recall 100%.

Στην αξιολόγηση όλων των 3.545 calibration windows, η combined rule αύξησε το recall από 99.3% σε 99.4%, μειώνοντας τα missed critical windows από 7 σε 6.

Παράλληλα, το precision μειώθηκε από 57.63% σε 53.76%, καθώς ο αριθμός των συνολικών alarms αυξήθηκε από 1.723 σε 1.849.

Επομένως, η προσθήκη του high-uncertainty mechanism παρουσιάζει trade-off μεταξύ sensitivity και alarm frequency, το οποίο πρέπει να αξιολογηθεί στο πλαίσιο του Agent 3.

 
---

## 9. R7.2 — Smooth Difficulty Function και Εξάλειψη Ασυνεχειών

### Αρχικό Πρόβλημα

Στη Revision 6, η difficulty function χρησιμοποιούσε πέντε περιοχές predicted RUL.

Για κάθε περιοχή εκτιμόταν μία σταθερή τιμή uncertainty scale, βάσει του μέσου απόλυτου σφάλματος των out-of-fold predictions.

Η προσέγγιση αυτή δημιουργούσε απότομες μεταβολές της αβεβαιότητας στα όρια μεταξύ διαδοχικών bins.

Ως αποτέλεσμα, δύο κινητήρες με σχεδόν ίδια προβλεπόμενη τιμή RUL μπορούσαν να λάβουν σημαντικά διαφορετικά prediction interval widths.

Η συγκεκριμένη ασυνέχεια δεν αντιστοιχούσε απαραίτητα σε πραγματική μεταβολή της κατάστασης υποβάθμισης.

### Διορθώσεις που Υλοποιήθηκαν

**1. Διατήρηση της Development-Based Difficulty Estimation**

- Διατηρήθηκαν οι out-of-fold predictions του development set.
- Χρησιμοποιήθηκαν 800 evaluation endpoints.
- Διατηρήθηκαν οι πέντε περιοχές predicted RUL.
- Για κάθε περιοχή υπολογίστηκε το μέσο απόλυτο σφάλμα.
- Η εκτίμηση της difficulty function δεν χρησιμοποιεί calibration ή official test labels.
- **Σημεία στον κώδικα:** Τμήματα 9.1 και 9.2 — Validation OOF Predictions και Smooth Difficulty Function.

**2. Υπολογισμός Bin Centres**

- Για κάθε predicted-RUL bin υπολογίστηκε η διάμεσος των προβλέψεων.
- Οι διάμεσοι χρησιμοποιούνται ως κέντρα αναφοράς της difficulty function.
- Η αντίστοιχη uncertainty scale υπολογίζεται από το μέσο απόλυτο prediction error.
- **Σημείο στον κώδικα:** Τμήμα 9.2 — Smooth Difficulty Function.

**3. Εφαρμογή Linear Interpolation**

- Αντικαταστάθηκε η σταθερή uncertainty scale ανά bin.
- Εφαρμόστηκε γραμμική παρεμβολή μεταξύ των bin centres.
- Η difficulty function μεταβάλλεται συνεχώς σε σχέση με την προβλεπόμενη τιμή RUL.
- Διατηρείται ελάχιστη τιμή uncertainty scale ίση με 1.
- **Σημείο στον κώδικα:** Τμήμα 9.2 — Smooth Difficulty Function.

**4. Ενσωμάτωση στη Συνολική Uncertainty Scale**

- Η smooth difficulty function συνδυάζεται με το fold-model disagreement.
- Η συνολική uncertainty scale χρησιμοποιείται στο normalized conformal calibration.
- Τα prediction intervals υπολογίζονται με βάση τη νέα κλίμακα.
- **Σημεία στον κώδικα:** Τμήματα 9.3–9.5 — Calibration Preprocessing, Normalized Scores και Conformal Intervals.

**5. Αποθήκευση των Difficulty Parameters**

- Αποθηκεύονται τα bin centres.
- Αποθηκεύονται οι αντίστοιχες sigma values.
- Οι παράμετροι ενσωματώνονται στα frozen artifacts.
- Δεν απαιτείται επανυπολογισμός της difficulty function κατά το standalone inference.
- **Σημεία στον κώδικα:** Τμήματα 9.7 και 11.1 — v3 Conformal Serialization και Deployment Package Preparation.

### Τελικό Αποτέλεσμα

Η τελική smooth difficulty function χρησιμοποιεί:

| Bin | Centre | Sigma | Endpoints |
|---|---:|---:|---:|
| 1 | 15.2548 | 5.2260 | 160 |
| 2 | 57.7473 | 12.7138 | 160 |
| 3 | 92.6879 | 20.3443 | 160 |
| 4 | 109.1270 | 15.4547 | 160 |
| 5 | 119.5483 | 6.7686 | 160 |

Η γραμμική παρεμβολή εξαλείφει τις απότομες αλλαγές της difficulty scale στα όρια των bins.

Η συνολική uncertainty estimation παραμένει input-dependent λόγω της πρόσθετης συνιστώσας model disagreement.

Η νέα συνάρτηση αποθηκεύεται ως μέρος του frozen v3 conformal configuration.

---

## 10. R7.3 — Ανάλυση Σταθερότητας του Conformal Quantile

### Αρχικό Πρόβλημα

Στη Revision 6, το conformal quantile υπολογιζόταν από 20 calibration scores, ένα ανά calibration κινητήρα.

Η επιλογή των calibration endpoints πραγματοποιούνταν τυχαία με προκαθορισμένο seed 42.

Η διαδικασία έδωσε:

`qhat = 2.6452`

Ωστόσο, η τιμή του conformal quantile μπορούσε να μεταβληθεί ανάλογα με την τυχαία επιλογή των endpoints.

Επομένως, ήταν αναγκαία η αξιολόγηση της σταθερότητας του qhat απέναντι σε διαφορετικές τυχαίες επιλογές calibration observations.

### Διορθώσεις που Υλοποιήθηκαν

**1. Διατήρηση της Αρχικής Calibration Διαδικασίας**

- Διατηρήθηκε το normalized split conformal framework.
- Χρησιμοποιούνται 20 calibration κινητήρες.
- Επιλέγεται ένα endpoint ανά κινητήρα.
- Διατηρείται η ονομαστική κάλυψη 90%.
- Διατηρείται το προκαθορισμένο seed 42.
- **Σημεία στον κώδικα:** Τμήματα 9.4 και 9.5 — Normalized Calibration Scores και Conformal Quantile.

**2. Επαναλαμβανόμενη Τυχαία Επιλογή Calibration Endpoints**

- Πραγματοποιήθηκαν 200 τυχαίες κληρώσεις endpoints.
- Σε κάθε κλήρωση επιλέχθηκε ένα endpoint ανά calibration κινητήρα.
- Για κάθε κλήρωση υπολογίστηκε νέο conformal quantile.
- Η διαδικασία πραγματοποιήθηκε αποκλειστικά στο calibration set.
- **Σημείο στον κώδικα:** Τμήμα 9.6.1 — qhat Stability Analysis.

**3. Σύγκριση της v2 και v3 Uncertainty Scale**

- Υπολογίστηκαν conformal quantiles με την αρχική binned difficulty function της v2.
- Υπολογίστηκαν αντίστοιχα quantiles με τη νέα smooth difficulty και model disagreement της v3.
- Χρησιμοποιήθηκαν συγκρίσιμες τυχαίες επιλογές endpoints.
- Υπολογίστηκαν median, standard deviation και 5ο–95ο εκατοστημόριο.
- **Σημείο στον κώδικα:** Τμήμα 9.6.1 — qhat Stability Analysis.

**4. Διατήρηση Προκαθορισμένου Frozen Quantile**

- Το τελικό conformal quantile δεν επιλέχθηκε από την καλύτερη από τις 200 κληρώσεις.
- Διατηρήθηκε το προκαθορισμένο seed 42.
- Το τελικό v3 quantile υπολογίστηκε:

  `qhat = 1.625274`

- Η ανάλυση των 200 κληρώσεων χρησιμοποιείται μόνο για την εκτίμηση σταθερότητας.
- **Σημεία στον κώδικα:** Τμήματα 9.4, 9.5 και 9.7 — Calibration, Conformal Quantile και v3 Freeze.

### Τελικό Αποτέλεσμα

Η ανάλυση 200 κληρώσεων έδωσε:

| Metric | v2 Binned Sigma | v3 Smooth + Disagreement |
|---|---:|---:|
| Median qhat | 2.1262 | 1.6264 |
| 5th percentile | 1.5194 | 1.1561 |
| 95th percentile | 3.1333 | 2.2754 |
| Standard deviation | 0.5467 | 0.3520 |

Η νέα μέθοδος παρουσίασε περίπου 35.6% μικρότερη τυπική απόκλιση του qhat στις συγκεκριμένες κληρώσεις.

Το τελικό frozen qhat της v3 είναι:

`qhat = 1.625274`

Η νέα calibration διαδικασία έδωσε:

| Metric | Result |
|---|---:|
| Calibration engines | 20 |
| Calibration endpoints | 20 |
| Nominal coverage | 90% |
| Conformal rank | 19 |
| Calibration PICP | 95% |
| Calibration MPIW | 40.5178 κύκλοι |

Η μείωση της διακύμανσης του qhat αποτελεί εμπειρικό αποτέλεσμα της ανάλυσης ευαισθησίας.

Η θεωρητική εγγύηση του split conformal εξακολουθεί να εξαρτάται από την κατάλληλη exchangeability μεταξύ calibration και μελλοντικών prediction endpoints.

Η υλοποίηση CV+/jackknife+ δεν πραγματοποιήθηκε και παραμένει πιθανή μελλοντική επέκταση για την επιστημονική δημοσίευση.

---

## 11. R7.4 — Δημιουργία v3, Model Freezing και Official Test Evaluation

### Αρχικό Πρόβλημα

Μετά την ολοκλήρωση της Revision 6, είχαν πραγματοποιηθεί επιπλέον εκτελέσεις ορισμένων κελιών serialization και metadata ενημέρωσης.

Αυτό είχε οδηγήσει σε αναντιστοιχία μεταξύ ορισμένων παλαιότερων hashes που είχαν καταγραφεί κατά την official test evaluation και των μεταγενέστερα αποθηκευμένων metadata artifacts.

Παρότι οι αλλαγές δεν είχαν τροποποιήσει το εκπαιδευμένο μοντέλο ή τις προβλέψεις της v2, απαιτήθηκε σαφέστερη διαχείριση των frozen artifacts.

Επιπλέον, οι αλλαγές της Revision 7 στη difficulty function και στο conformal calibration απαιτούσαν νέα έκδοση των deployment artifacts.

### Διορθώσεις που Υλοποιήθηκαν

**1. Διατήρηση του Τελικού Point-Prediction Model**

- Διατηρήθηκε η επιλεγμένη XGBoost configuration.
- Δεν πραγματοποιήθηκε νέα επιλογή μοντέλου βάσει official test results.
- Το τελικό point estimator παρέμεινε αμετάβλητο.
- Οι νέες αλλαγές περιορίστηκαν στην uncertainty estimation, στο conformal calibration και στις escalation rules.
- **Σημεία στον κώδικα:** Τμήματα 8.1–8.4 και 9.1–9.7 — Final Model Selection, Refit και Conformal Framework.

**2. Δημιουργία Ξεχωριστής v3 Artifact Configuration**

- Δημιουργήθηκε ξεχωριστός κατάλογος frozen artifacts:

  `cmapss_frozen_v3`

- Διατηρήθηκαν χωριστά τα προηγούμενα v2 artifacts.
- Η νέα έκδοση περιλαμβάνει:
  - Final XGBoost model.
  - Final scaler.
  - Five fold models και scalers.
  - Smooth difficulty parameters.
  - Conformal quantile.
  - Escalation configuration.
  - Metadata.
  - Integrity hashes.
- **Σημεία στον κώδικα:** Τμήματα 9.7 και 10.3 — v3 Serialization και Agent 1 Configuration Freeze.

**3. Εφαρμογή Integrity Verification**

- Αποθηκεύτηκαν SHA-256 integrity hashes.
- Ελέγχθηκε η ακεραιότητα των frozen artifacts.
- Επαληθεύτηκε ότι το τελικό model hash παρέμεινε αμετάβλητο κατά τη δημιουργία της v3 configuration.
- Ελέγχθηκαν 18 αρχεία κατά τη διαδικασία v3 artifact serialization.
- **Σημεία στον κώδικα:** Τμήματα 9.7, 10.3 και 13.1 — Artifact Serialization, Configuration Freeze και Frozen Model Verification.

**4. Επαλήθευση του Standalone Package πριν από το Official Test**

- Δημιουργήθηκε το ενημερωμένο deployment package.
- Εκτελέστηκαν automated regression tests.
- Εκτελέστηκε standalone CLI prediction.
- Πραγματοποιήθηκε σύγκριση με reference outputs.
- Οι έλεγχοι ολοκληρώθηκαν πριν από το Part 13 της official test evaluation.
- **Σημεία στον κώδικα:** Τμήματα 11.1–11.3 και 12.1–12.4 — Deployment και Pre-Test Verification.

**5. Official FD001 Test Evaluation με Frozen v3 Configuration**

- Πραγματοποιήθηκε αξιολόγηση σε 100 official test κινητήρες.
- Δεν αποκλείστηκε κάποιος κινητήρας από την αξιολόγηση.
- Υπολογίστηκαν MAE, RMSE, R² και NASA Score.
- Υπολογίστηκαν PICP και MPIW.
- Υπολογίστηκε το νέο escalation rate.
- Εξετάστηκε ο αριθμός κρίσιμων κινητήρων που δεν ενεργοποίησαν escalation.
- Δεν πραγματοποιήθηκε νέο model retuning με βάση τα test αποτελέσματα.
- **Σημείο στον κώδικα:** Τμήμα 13.1 — Frozen Model Verification & Official Test Evaluation.

**6. Engine-Level Bootstrap Statistical Analysis**

- Πραγματοποιήθηκαν 2.000 bootstrap repetitions.
- Η επαναδειγματοληψία έγινε σε επίπεδο κινητήρα.
- Υπολογίστηκαν 95% percentile confidence intervals για τις regression metrics.
- Υπολογίστηκαν αντίστοιχα confidence intervals για PICP και MPIW.
- **Σημείο στον κώδικα:** Τμήμα 13.2 — Engine-Level Bootstrap Confidence Intervals.

**7. Τεκμηρίωση της Εξέλιξης των Εκδόσεων**

- Η αρχική υλοποίηση αναφέρεται ως v1.
- Η Revision 6 αναφέρεται ως v2.
- Η Revision 7 αναφέρεται ως v3.
- Καταγράφεται ότι το official test είχε ήδη χρησιμοποιηθεί σε προηγούμενες εκδόσεις.
- Η τελική αξιολόγηση δεν παρουσιάζεται ως πλήρως ανεπηρέαστη από την ιστορική διαδικασία ανάπτυξης.
- **Σημεία στον κώδικα:** Εισαγωγικό Markdown, Part 13 και Part 16 — Official Test και Scientific Limitations.

### Τελικό Αποτέλεσμα

Η official FD001 test evaluation της v3 έδωσε:

| Metric | v2 | v3 |
|---|---:|---:|
| MAE | 9.5950 | 9.5950 |
| RMSE | 13.0484 | 13.0484 |
| R² | 0.8940 | 0.8940 |
| NASA Score | 292.6103 | 292.6103 |
| PICP | 97% | 96% |
| MPIW | 51.5507 | 43.1448 |
| Escalation Rate | 71% | 49% |
| Missed Critical Engines | 0 | 0 |

Η μείωση του μέσου interval width είναι περίπου 16.3%.

Τα regression metrics παρέμειναν αμετάβλητα, καθώς διατηρήθηκε το ίδιο τελικό point-prediction model.

Η νέα uncertainty estimation και η νέα escalation policy βελτίωσαν την πρακτική επιλεκτικότητα του συστήματος στο συγκεκριμένο test.

Τα 95% bootstrap confidence intervals είναι:

| Metric | Lower | Upper |
|---|---:|---:|
| MAE | 7.9208 | 11.3315 |
| RMSE | 10.6995 | 15.3091 |
| R² | 0.8379 | 0.9334 |
| NASA Score | 177.1285 | 433.1776 |
| PICP | 0.9200 | 0.9900 |
| MPIW | 39.8614 | 46.4904 |

Οι αποθηκευμένες έξοδοι του τελικού notebook επιβεβαιώνουν την ολοκλήρωση των διαδοχικών βημάτων serialization, pre-test verification και official test evaluation.

Η πλήρης αναπαραγωγιμότητα ενός νέου Restart & Run All σε ανεξάρτητο runtime παραμένει ξεχωριστή απαίτηση από την επιτυχή εκτέλεση των συγκεκριμένων βημάτων.

---

## 12. R7.5 — Διατήρηση του Αρχικού Cost Optimization Code για τον Agent 3

### Αρχικό Πρόβλημα

Στην αρχική υλοποίηση, το Part 10 περιλάμβανε cost-based maintenance optimization.

Κατά τη Revision 6, ο σχετικός κώδικας αφαιρέθηκε από τον Agent 1, καθώς η οικονομική βελτιστοποίηση αποτελεί αρμοδιότητα του Agent 3.

### Διορθώσεις που Υλοποιήθηκαν

**1. Διαχωρισμός Αρμοδιοτήτων**

- Ο Agent 1 περιορίζεται στην πρόβλεψη RUL, την ποσοτικοποίηση της αβεβαιότητας και το escalation.
- Αφαιρέθηκαν οι cost-based maintenance decisions και οι αντίστοιχες εξαρτήσεις από το standalone deployment.
- **Σημεία στον κώδικα:** Τμήματα 10.1–10.3 και 11.1–11.3.

**2. Διατήρηση του Αρχικού Κώδικα**

- Ο αρχικός κώδικας εξήχθη και αποθηκεύτηκε στο GitHub.
- **Διαδρομή:** [`agent3_draft/cost_policy_v1.py`](agent3_draft/cost_policy_v1.py).
- Διατηρήθηκαν οι συναρτήσεις κόστους, η safety-margin optimization, η αξιολόγηση πολιτικών συντήρησης και η maintenance scheduling logic.
- Το ενεργό Agent 1 pipeline παραμένει ανεπηρέαστο.

### Τελικό Αποτέλεσμα

Ο λειτουργικός διαχωρισμός των δύο agents έχει διατηρηθεί και ο αρχικός κώδικας οικονομικής βελτιστοποίησης είναι διαθέσιμος για μελλοντική αξιοποίηση.

Το αποθηκευμένο αρχείο αποτελεί research draft και απαιτεί προσαρμογή στο τελικό Agent 1 output contract και στα νέα conformal intervals.

**Κατάσταση R7.5: Ολοκληρωμένο ως προς την εξαγωγή και αποθήκευση του αρχικού κώδικα. Η ανάπτυξη του αυτόνομου Agent 3 αποτελεί επόμενο στάδιο της εργασίας.**

---

## 13. R7.6 — RUL Cap Ablation και Ερμηνεία της Διαφοράς CV/Test Performance

### Αρχικό Πρόβλημα

Στη Revision 6, εφαρμόστηκε RUL cap 125 κύκλων.

Ωστόσο, η επίδραση του cap στην απόδοση δεν είχε απομονωθεί πειραματικά από τις υπόλοιπες μεθοδολογικές αλλαγές.

Επιπλέον, παρατηρήθηκε διαφορά μεταξύ της επίδοσης στο cross-validation και της επίδοσης στο official test.

Συγκεκριμένα:

- Mean CV RMSE περίπου 15.77 κύκλοι.
- Official test RMSE περίπου 13.05 κύκλοι.

Η διαφορά απαιτούσε τεκμηριωμένη ερμηνεία, χωρίς να αποδοθεί αυθαίρετα σε μία συγκεκριμένη αιτία.

### Διορθώσεις που Υλοποιήθηκαν

**1. Δημιουργία RUL Cap Ablation Experiment**

- Χρησιμοποιήθηκε η τελική επιλεγμένη XGBoost configuration.
- Εκπαιδεύτηκαν μοντέλα με capped RUL target.
- Εκπαιδεύτηκαν αντίστοιχα μοντέλα με uncapped RUL target.
- Η σύγκριση πραγματοποιήθηκε αποκλειστικά στο development cross-validation.
- Το official test δεν χρησιμοποιήθηκε.
- **Σημείο στον κώδικα:** Τμήμα 8.3.3 — RUL Cap Ablation Study.

**2. Χρήση Κοινών Cross-Validation Splits**

- Χρησιμοποιήθηκαν τα ίδια πέντε GroupKFold splits.
- Κάθε πείραμα αξιολογήθηκε στα ίδια endpoints.
- Διατηρήθηκε η ίδια selected XGBoost configuration.
- Χρησιμοποιήθηκε κοινό capped evaluation target 125 κύκλων.
- **Σημεία στον κώδικα:** Τμήματα 4.7 και 8.3.3 — GroupKFold Validation και Cap Ablation.

**3. Υπολογισμός Συγκριτικών Regression Metrics**

- Υπολογίστηκαν RMSE και MAE.
- Υπολογίστηκε R².
- Υπολογίστηκε NASA Score.
- Υπολογίστηκαν mean και standard deviation των fold-level αποτελεσμάτων.
- **Σημείο στον κώδικα:** Τμήμα 8.3.3 — RUL Cap Ablation Results.

**4. Εξέταση της Διαφοράς μεταξύ CV και Official Test**

- Στο cross-validation αξιολογούνται πολλαπλά endpoints από διαφορετικά στάδια λειτουργίας.
- Στο official test χρησιμοποιείται το τελευταίο διαθέσιμο παράθυρο κάθε κινητήρα.
- Στο official FD001 test, 34 από τους 100 κινητήρες έχουν capped RUL στην περιοχή 100–125 κύκλων.
- Οι διαφορές στην κατανομή των evaluation endpoints αποτελούν πιθανή εξήγηση της διαφοράς RMSE.
- Η αιτιώδης επίδραση των συγκεκριμένων διαφορών δεν απομονώθηκε με ξεχωριστό matched-endpoint experiment.
- **Σημεία στον κώδικα:** Τμήματα 4.5, 8.3.3 και 13.1 — Endpoint Sampling, Cap Ablation και Official Test Evaluation.

### Τελικό Αποτέλεσμα

Το ablation experiment έδωσε:

| Training Target | Mean RMSE | RMSE SD | Mean MAE | MAE SD | Mean R² | Mean NASA Score |
|---|---:|---:|---:|---:|---:|---:|
| Capped RUL | 15.7735 | 1.7203 | 12.1015 | 1.4457 | 0.8513 | 768.0142 |
| Uncapped RUL | 18.7499 | 1.2254 | 12.6512 | 1.0673 | 0.7911 | 2345.7004 |

Η εκπαίδευση με capped RUL target μείωσε το mean CV RMSE περίπου κατά 15.9% σε σύγκριση με την εκπαίδευση χωρίς cap, όταν και οι δύο μέθοδοι αξιολογήθηκαν ως προς κοινό capped target.

Το αποτέλεσμα υποστηρίζει τη χρήση RUL cap για το συγκεκριμένο prediction task.

Δεν τεκμηριώνει όμως γενική υπεροχή του capped μοντέλου σε απεριόριστη πρόβλεψη RUL.

Η διαφορά μεταξύ CV και official test RMSE μπορεί να σχετίζεται με τις διαφορετικές κατανομές των evaluation endpoints.

Η συγκεκριμένη ερμηνεία καταγράφεται ως πιθανή εξήγηση και όχι ως αποδεδειγμένη αιτία.

Η προηγούμενη εκκρεμότητα σχετικά με την απομόνωση της επίδρασης του RUL cap έχει αντιμετωπιστεί μέσω του συγκεκριμένου CV ablation.

---

## 14. R7.7 — Repository Organization, Naming και Python Compatibility

### Αρχικό Πρόβλημα

Μετά τη Revision 6, υπήρχαν ασυνέπειες στις ονομασίες των repository folders και αναφορές σε προηγούμενες εκδόσεις των artifacts.

Επιπλέον, δεν είχε επιβεβαιωθεί η συμβατότητα του standalone package σε ανεξάρτητα Python environments.

### Διορθώσεις που Υλοποιήθηκαν

**1. Οργάνωση του Repository**

- Διορθώθηκε η γραφή `cmpass` σε `cmapss`.
- Δημιουργήθηκαν τα ενημερωμένα v3 deployment και scientific results archives.
- Η οριστική ονομασία των δημοσιευμένων φακέλων ολοκληρώθηκε στη Revision 8 (R8.2).

**2. Ενημέρωση του Deployment Package**

- Ενημερώθηκαν το `requirements.txt` και το deployment README.
- Συμπεριλήφθηκαν τα πέντε fold models και οι αντίστοιχοι scalers.
- Τεκμηριώθηκαν η smooth uncertainty estimation και η escalation reason `high_uncertainty`.

**3. Έλεγχος του Standalone Package**

- Εκτελέστηκαν επιτυχώς τα εννέα regression tests στο development environment.
- Επιβεβαιώθηκε η συμφωνία με τις reference predictions.
- Ελέγχθηκαν η standalone εκτέλεση και η ακεραιότητα των artifacts.

**4. Δοκιμή σε Καθαρό Python Environment**

- Στη Python 3.11 παρουσιάστηκε ασυμβατότητα των pinned dependencies.
- Στη Python 3.12 παρουσιάστηκαν οκτώ errors κατά την εκτέλεση των regression tests.

**5. Τελικός Έλεγχος της Δημοσιευμένης Τεκμηρίωσης**

- Ενημερώθηκαν τα README και τα πειραματικά αποτελέσματα της Revision 7.
- Επιβεβαιώθηκε η συμφωνία των conformal parameters και evaluation metrics με τα αποτελέσματα της v3.

### Τελικό Αποτέλεσμα της Revision 7

| Verification | Result |
|---|---|
| v3 Artifact Integrity | PASSED |
| Development Runtime Regression Tests | 9/9 PASSED |
| Standalone CLI Verification | PASSED |
| Reference Comparison | PASSED |
| Final ZIP Verification | PASSED |
| Python 3.11 Clean Installation | FAILED |
| Python 3.12 Clean Regression Tests | FAILED — 8 errors |

Τα προβλήματα συμβατότητας αποτελούσαν εκκρεμότητες κατά την ολοκλήρωση της Revision 7.

Επιλύθηκαν στη Revision 8 με τη δημιουργία του φορητού deployment package v3.1, όπως τεκμηριώνεται στο R8.1.

---

## 15. Συνολική Αξιολόγηση της Revision 7

### Αρχικό Πρόβλημα

Η Revision 6 βελτίωσε σημαντικά την ακρίβεια πρόβλεψης RUL και την ποιότητα των conformal intervals.

Ωστόσο, παρέμεναν περιορισμοί σχετικά με:

- Την εξάρτηση της αβεβαιότητας αποκλειστικά από την προβλεπόμενη τιμή RUL.
- Το υψηλό ποσοστό escalation.
- Τις ασυνέχειες της difficulty function.
- Τη σταθερότητα του conformal quantile.
- Την αναπαραγωγιμότητα του frozen deployment.
- Την πειραματική αξιολόγηση της επίδρασης του RUL cap.
- Τη συμβατότητα με ανεξάρτητο Python environment.

### Διορθώσεις που Υλοποιήθηκαν

**1. Βελτίωση της Uncertainty Estimation**

- Εφαρμόστηκε smooth difficulty estimation.
- Εισήχθη fold-model disagreement.
- Δημιουργήθηκε input-dependent uncertainty scale.
- **Σημεία στον κώδικα:** Τμήματα 8.3.2 και 9.1–9.5.

**2. Βελτίωση του Escalation Mechanism**

- Αντικαταστάθηκε η wide-interval escalation rule.
- Εισήχθη το `high_uncertainty`.
- Διατηρήθηκε το προκαθορισμένο warning horizon.
- **Σημεία στον κώδικα:** Τμήματα 9.6.2 και 10.1–10.3.

**3. Βελτίωση του Conformal Calibration**

- Εφαρμόστηκε normalized conformal calibration με input-dependent sigma.
- Πραγματοποιήθηκαν 200 επαναλαμβανόμενες επιλογές calibration endpoints.
- Αξιολογήθηκε η σταθερότητα του qhat.
- **Σημεία στον κώδικα:** Τμήματα 9.4–9.6.1.

**4. Δημιουργία και Επαλήθευση της v3**

- Δημιουργήθηκαν νέα frozen artifacts.
- Ενημερώθηκε το standalone deployment.
- Πραγματοποιήθηκαν automated regression tests.
- Εκτελέστηκε η τελική official FD001 test evaluation.
- **Σημεία στον κώδικα:** Τμήματα 9.7, 10.3, Parts 11–13 και Part 17.

**5. Πειραματική Τεκμηρίωση**

- Πραγματοποιήθηκε RUL cap ablation.
- Τεκμηριώθηκε η πιθανή επίδραση των διαφορετικών evaluation distributions στη διαφορά CV/test RMSE.
- Υπολογίστηκαν engine-level bootstrap confidence intervals.
- **Σημεία στον κώδικα:** Τμήματα 8.3.3 και 13.1–13.2.

### Τελικό Αποτέλεσμα

Ο Agent 1 v3 επιτυγχάνει στο official NASA C-MAPSS FD001 test set:

| Metric | Final v3 Result |
|---|---:|
| Selected Model | XGBoost |
| MAE | 9.5950 cycles |
| RMSE | 13.0484 cycles |
| R² | 0.8940 |
| NASA Score | 292.6103 |
| Nominal Coverage | 90% |
| Empirical PICP | 96% |
| MPIW | 43.1448 cycles |
| Escalation Rate | 49% |
| Critical Engines | 30 |
| Missed Critical Engines | 0 |

Η Revision 7 βελτίωσε την αβεβαιότητα πρόβλεψης και την επιλεκτικότητα του escalation mechanism χωρίς να αλλάξει το τελικό regression model.

Η μείωση του interval width και του escalation rate αποτελεί σημαντικό πρακτικό αποτέλεσμα για τη λειτουργία του Agent 1.


# End of Revision 7

---

# Revision 8 — FD001 Portability and Final Reporting Corrections

## Part A — FD001

## 16. R8.1 — Φορητότητα του Standalone Package (v3.1)

### Αρχικό Πρόβλημα

Το deployment package της Revision 7 παρουσίαζε προβλήματα συμβατότητας σε ανεξάρτητα Python environments, λόγω των serialized αρχείων `.joblib` και των συγκεκριμένων εκδόσεων των βιβλιοθηκών.

### Διορθώσεις που Υλοποιήθηκαν

- Τα έξι εκπαιδευμένα XGBoost μοντέλα αποθηκεύτηκαν σε native JSON format.
- Οι αντίστοιχοι scalers αποθηκεύτηκαν σε JSON με τις παραμέτρους mean και scale.
- Προσαρμόστηκαν το `predict.py` και το `requirements.txt`.
- Ελέγχθηκε η ισοδυναμία των προβλέψεων και των uncertainty outputs σε 3.545 calibration windows από 20 κινητήρες.
- Πραγματοποιήθηκαν regression tests σε καθαρά Python 3.11 και 3.12 environments.

### Τελικό Αποτέλεσμα

| Verification | Result |
|---|---|
| Maximum Absolute Prediction Difference | 0.0000 |
| Maximum Uncertainty Output Difference | 0.0000 |
| Escalation Consistency | PASSED |
| Python 3.11 Regression Tests | 9/9 PASSED |
| Python 3.12 Regression Tests | 9/9 PASSED |

Η έκδοση v3.1 αποτελεί αποκλειστικά αλλαγή στη συσκευασία και τη φορητότητα του Agent 1.

Δεν πραγματοποιήθηκε επανεκπαίδευση, επαναβαθμονόμηση ή νέα αξιολόγηση στο official FD001 test set.

**Αρχεία τεκμηρίωσης:**

- `agent1_cmapss_package_v3/migration_parity.json`
- `python_compatibility_tests/`

---

## 17. R8.2 — Repository Organization και Ονομασίες Φακέλων

### Διορθώσεις που Υλοποιήθηκαν

- Οριστικοποιήθηκαν οι ονομασίες των βασικών repository folders:
  - `agent1_cmapss_package_v3/`
  - `cmapss_results_v3/`
- Αφαιρέθηκαν οι περιττές εκδόσεις του deployment package από την ενεργή δομή του repository.
- Ενημερώθηκαν το κεντρικό README και οι διαδρομές εκτέλεσης.
- Δημιουργήθηκαν ξεχωριστοί φάκελοι για την τεκμηρίωση της συμβατότητας Python και των διορθώσεων CV.

### Τελικό Αποτέλεσμα

Η δομή του repository συμφωνεί με τις ζητούμενες ονομασίες.

Το deployment package διατηρεί την εσωτερική έκδοση v3.1, ανεξάρτητα από την ονομασία του φακέλου.

---

## 18. R8.3 — Ενιαία Τυπική Απόκλιση στα Cross-Validation Results

### Αρχικό Πρόβλημα

Η τυπική απόκλιση του CV RMSE εμφανιζόταν διαφορετική κατά την επιλογή μοντέλου και το RUL cap ablation, λόγω της χρήσης διαφορετικών συμβάσεων υπολογισμού.

### Διορθώσεις που Υλοποιήθηκαν

- Υιοθετήθηκε η δειγματική τυπική απόκλιση (`ddof=1`) για την παρουσίαση όλων των CV αποτελεσμάτων.
- Ενημερώθηκαν τα αντίστοιχα κελιά του notebook, οι πίνακες, τα διαγράμματα και τα reporting metadata.
- Οι διορθώσεις υπολογίστηκαν από τα 165 ήδη αποθηκευμένα CV runs των 21 υποψηφίων.
- Διατηρήθηκε η αρχική συνάθροιση των πέντε folds για ML και των δεκαπέντε fold–seed runs για DL.
- Επαναϋπολογίστηκε ο κανόνας επιλογής μίας τυπικής απόκλισης.

### Τελικό Αποτέλεσμα

| Metric | Corrected Result |
|---|---:|
| Minimum-RMSE Candidate | LSTM / tuned 2 |
| Minimum Mean RMSE | 15.1691 |
| Minimum-RMSE Candidate Sample SD | 0.9997 |
| One-SD Threshold | 16.1688 |
| Selected Model | XGBoost / tuned 4 |
| Selected Model Mean RMSE | 15.7735 |
| Selected Model Sample SD | 1.7203 |

Η διορθωμένη CV RMSE του XGBoost είναι **15.77 ± 1.72 κύκλοι**, σε πλήρη συμφωνία με το RUL cap ablation.

Το σύνολο των επιλέξιμων υποψηφίων και η επιλογή του τελικού μοντέλου παραμένουν αμετάβλητα.

Δεν μεταβλήθηκαν οι εκπαιδευμένες παράμετροι, τα conformal αποτελέσματα ή οι προηγούμενες μετρικές του official test set.

**Αρχεία τεκμηρίωσης:**

- `cv_sd_standardization/update_fd001_r83.py`
- `cv_sd_standardization/R83_reporting_check.json`

---

## 19. R8.4 — Τελικές Διορθώσεις Τεκμηρίωσης

### Διορθώσεις που Υλοποιήθηκαν

- Αφαιρέθηκε ο διπλός τίτλος «6. Τελικός Έλεγχος της Δημοσιευμένης Τεκμηρίωσης» από το R7.7.
- Το αρχείο του Agent 3 διατηρήθηκε αμετάβλητο ως research draft για μελλοντική ανάπτυξη.

---

# End of Revision 8 — Part A (FD001)
---

# Revision 8 — Part B (FD004)

Η υλοποίηση του FD004 πραγματοποιήθηκε αποκλειστικά με τα δεδομένα εκπαίδευσης, διατηρώντας τη βασική μεθοδολογία του FD001.

Οι 249 κινητήρες διαχωρίστηκαν σε 199 development και 50 calibration engines.

Το official FD004 test set δεν έχει χρησιμοποιηθεί.

## 20. F1 — Αναγνώριση Συνθηκών Λειτουργίας

### Διορθώσεις που Υλοποιήθηκαν

- Εφαρμόστηκε KMeans clustering στα τρία operational settings.
- Ορίστηκαν έξι operating regimes.
- Το clustering προσαρμόζεται αποκλειστικά στους training engines κάθε fold.
- Οι validation και calibration engines δεν συμμετέχουν στο fitting.

### Τελικό Αποτέλεσμα

Επιβεβαιώθηκε η αναγνώριση και των έξι regimes, χωρίς επικάλυψη μεταξύ training και validation engines.

**Σημεία στον κώδικα:** Τμήματα 4.1–4.2 του FD004 notebook.

---

## 21. F2 — Regime-Specific Normalization

### Διορθώσεις που Υλοποιήθηκαν

- Δημιουργήθηκε ξεχωριστός scaler για κάθε regime.
- Οι παράμετροι κανονικοποίησης υπολογίζονται αποκλειστικά από τα training δεδομένα κάθε fold.
- Κάθε fold-model διατηρεί τις δικές του preprocessing παραμέτρους.

### Τελικό Αποτέλεσμα

Η κανονικοποίηση ενίσχυσε την απόλυτη συσχέτιση χαρακτηριστικών αισθητήρων με το RUL.

| Sensor | Raw Correlation | Normalized Correlation |
|---|---:|---:|
| Sensor_4 | -0.0582 | -0.7251 |
| Sensor_11 | -0.0699 | -0.7676 |

Οι παραπάνω συσχετίσεις υπολογίστηκαν διαγνωστικά στο training subset του πρώτου outer fold.

Ελέγχθηκαν 108 εγγραφές του inner-fold regime audit, χωρίς engine overlap.

**Σημεία στον κώδικα:** Τμήματα 4.1–4.7.

---

## 22. F3 — Nested Feature Selection

### Διορθώσεις που Υλοποιήθηκαν

- Η επιλογή αισθητήρων πραγματοποιείται μέσα στο cross-validation.
- Χρησιμοποιείται nonlinear feature ranking μέσω Extra Trees.
- Συγκρίνονται τρεις πολιτικές: all nonconstant sensors, top 14 και top 10.
- Η επιλογή βασίζεται στο mean endpoint RMSE του inner GroupKFold, χρησιμοποιώντας σταθερό XGBoost proxy.

### Τελικό Αποτέλεσμα

| Outer Fold | Selected Policy |
|---|---|
| 1 | Top 14 |
| 2 | Top 10 |
| 3 | Top 14 |
| 4 | Top 14 |
| 5 | Top 14 |

Κατά το τελικό refit επιλέχθηκαν 17 μη σταθεροί αισθητήρες, συμπεριλαμβανομένου του Sensor_15.

Δεν πραγματοποιήθηκε αποκλεισμός αισθητήρων αποκλειστικά βάσει γραμμικής συσχέτισης.

**Σημεία στον κώδικα:** Τμήματα 4.3–4.7 και 8.2.

---

## 23. F4 — Διαχείριση Σύντομων Ιστορικών

### Διορθώσεις που Υλοποιήθηκαν

- Συγκρίθηκαν temporal windows μεγέθους 15, 19 και 30 κύκλων.
- Εφαρμόστηκε first-row left padding για ιστορικά μικρότερα από το επιλεγμένο παράθυρο.
- Στο CV περιλαμβάνεται τουλάχιστον ένα endpoint πριν από τον κύκλο 30 ανά κινητήρα, όπου είναι διαθέσιμο.
- Η επιλογή του window πραγματοποιήθηκε αποκλειστικά στο development CV.

### Τελικό Αποτέλεσμα

Το επιλεγμένο τελικό window είναι 30 κύκλοι.

Στο calibration περιλαμβάνονται επτά endpoints με ιστορικό μικρότερο των 30 κύκλων, χωρίς αποκλεισμό κινητήρων.

| Verification | Result |
|---|---|
| Short-history padding | PASSED |
| Excluded calibration engines | 0 |
| Official test evaluation | NOT PERFORMED |

**Σημεία στον κώδικα:** Τμήματα 4.4–4.7 και 8.2.

---

## 24. F5 — Conformal Calibration και Σταθερότητα του qhat

### Διορθώσεις που Υλοποιήθηκαν

- Χρησιμοποιήθηκαν 50 ανεξάρτητοι calibration engines.
- Επιλέχθηκε ένα endpoint ανά κινητήρα με προκαθορισμένο seed 42.
- Διατηρήθηκε η normalized conformal μεθοδολογία της v3: smooth difficulty και fold-model disagreement.
- Επαναλήφθηκε η ανάλυση σταθερότητας με 200 endpoint draws.

### Τελικό Αποτέλεσμα

| Metric | Result |
|---|---:|
| Nominal Coverage | 90% |
| Conformal Rank | 46 |
| qhat | 2.446385 |
| Calibration PICP | 92% |
| Calibration MPIW | 54.1834 cycles |
| Excluded Calibration Engines | 0 |

**Κάλυψη και πλάτος ανά ζώνη RUL:**

| RUL Band | Engines | PICP | MPIW |
|---|---:|---:|---:|
| 0–25 | 4 | 100% | 49.26 |
| 25–50 | 11 | 90.91% | 70.16 |
| 50–75 | 5 | 100% | 90.78 |
| 75–100 | 6 | 50% | 55.17 |
| 100–125 | 24 | 100% | 39.81 |

**Σταθερότητα qhat — 200 κληρώσεις:**

| Method | qhat Sample SD |
|---|---:|
| Smooth difficulty only | 0.7797 |
| Smooth difficulty + disagreement | 0.4908 |

Το τελικό qhat διατηρήθηκε στο προκαθορισμένο seed 42.

Η χαμηλή εμπειρική κάλυψη στη ζώνη 75–100 καταγράφεται ως περιορισμός. Η συγκεκριμένη ζώνη περιλαμβάνει μόνο έξι calibration engines.

Τα calibration αποτελέσματα είναι περιγραφικά και δεν αποτελούν ανεξάρτητη test evaluation.

**Σημεία στον κώδικα:** Τμήματα 9.1–9.6.

---

## 25. F6 — Model Selection και One-Standard-Deviation Rule

### Διορθώσεις που Υλοποιήθηκαν

- Διατηρήθηκαν οι έξι οικογένειες μοντέλων του FD001.
- Αξιολογήθηκαν 21 υποψήφιες configurations σε 165 CV runs.
- Χρησιμοποιήθηκε δειγματική τυπική απόκλιση (`ddof=1`).
- Εφαρμόστηκε ο ίδιος κανόνας επιλογής μίας τυπικής απόκλισης.

### Τελικό Αποτέλεσμα

| Model | Best CV RMSE Mean ± Sample SD |
|---|---:|
| Dummy Regressor | 40.6606 ± 0.5532 |
| Ridge Regression | 17.5327 ± 0.7584 |
| Random Forest | 16.4179 ± 0.4949 |
| XGBoost | 14.9365 ± 0.4601 |
| CNN | 17.9221 ± 0.9209 |
| LSTM | 13.7599 ± 0.7818 |

Το one-SD threshold είναι 14.5417 κύκλοι.

Μόνο οι τρεις LSTM configurations βρίσκονται εντός του ορίου.

Επιλέχθηκε το **LSTM / tuned 2**, βάσει του προκαθορισμένου κανόνα επιλογής.

Πραγματοποιήθηκε τελικό refit στους 199 development engines και αποθηκεύτηκαν τα πέντε fold-models. Η μέγιστη διαφορά στους ελέγχους fold-refit και save/load parity ήταν μηδενική.

**Σημεία στον κώδικα:** Parts 7 και 8.

---

## 26. F7 — Κοινός Κώδικας FD001 και FD004

### Διορθώσεις που Υλοποιήθηκαν

Δημιουργήθηκε το κοινό module `cmapss_common.py`, το οποίο χρησιμοποιείται από τα δύο notebooks.

Οι κοινές συναρτήσεις περιλαμβάνουν:

- RUL target construction.
- Endpoint sampling.
- Smooth difficulty estimation.
- Conformal quantile και prediction intervals.
- Coverage metrics και RUL band analysis.
- Agent 1 output contract και escalation rules.

Οι dataset-specific preprocessing παράμετροι και τα εκπαιδευμένα μοντέλα παραμένουν ξεχωριστά.

### Τελικό Αποτέλεσμα

Πραγματοποιήθηκε έλεγχος συμφωνίας με τα ήδη αποθηκευμένα FD001 calibration αποτελέσματα.

| Verification | Result |
|---|---|
| Shared Module Integrity | PASSED |
| Frozen Calibration Artifacts | PASSED |
| RUL Targets and Endpoint Sampling | PASSED |
| Smooth Difficulty | PASSED |
| Conformal Quantile and Intervals | PASSED |
| Coverage Metrics and RUL Bands | PASSED |
| Escalation Verification | PASSED |

Δεν πραγματοποιήθηκε επανεκπαίδευση του FD001 ή τροποποίηση των εγκεκριμένων frozen artifacts.

**Σημεία στον κώδικα:** `cmapss_common.py` και Part 18 του FD001 notebook.

---

## 27. Συνολική Κατάσταση της Revision 8 — Part B

Ολοκληρώθηκαν η ανάπτυξη, η nested cross-validation διαδικασία, η επιλογή μοντέλου, το conformal calibration και η ενσωμάτωση του κοινού κώδικα.

**Αρχεία τεκμηρίωσης:**

- `Agent_1_C-MAPSS_FD004.ipynb`
- `Agent_1_C-MAPSS.ipynb`
- `cmapss_common.py`
- `cmapss_results_fd004/`

Τα FD004 artifacts έχουν αποθηκευτεί με SHA-256 integrity verification και είναι διαθέσιμα για έλεγχο.

**Το official FD004 test set παραμένει ανέγγιχτο. Η τελική αξιολόγηση θα πραγματοποιηθεί μόνο μετά την έγκριση του επιβλέποντος.**

# End of Revision 8 — Part B (FD004)
---

# Revision 9 — FD004 Diagnostic Analysis and Reproducibility

## 28. R9.1 — Διερεύνηση των Μηχανών 17, 105 και 185

Ελέγχθηκαν και τα 1.990 development OOF endpoints.

Από τα 947 σημεία με προβλεπόμενο RUL ≥ 115,
κανένα δεν εμφάνισε πραγματικό RUL ≤ 50.

Η μηχανή 185 παρουσίασε απότομη μεταβολή των
αισθητήρων μεταξύ των κύκλων 196 και 197,
χωρίς αλλαγή operating regime.

Οι μεταβολές και των 17 επιλεγμένων αισθητήρων
βρέθηκαν εκτός του παρατηρημένου εύρους των
αντίστοιχων development windows.

Δεν πραγματοποιήθηκε τροποποίηση της μεθόδου,
επανεκπαίδευση ή recalibration.

**Αρχεία τεκμηρίωσης:** `r9_1_calibration_diagnostics/`

---

## 29. R9.2 — Τεκμηρίωση Επιλογής Preprocessing

Διορθώθηκε το σχόλιο του tie-break στο κεφάλαιο 4.5,
ώστε να ανταποκρίνεται στην πραγματική σειρά επιλογής.

Η διαφορά RMSE μεταξύ των πολιτικών `all` και `top14`
είναι μόλις 0.0040 κύκλοι και θεωρείται αμελητέα.

Τέσσερα από τα πέντε outer folds επέλεξαν `top14`.

Διευκρινίστηκε επίσης ότι η επιλογή preprocessing
πραγματοποιείται με XGBoost proxy, ενώ το τελικό
μοντέλο είναι LSTM.

Η αρχική επιλογή χαρακτηριστικών παραμένει αμετάβλητη.
---

## 30. R9.3 — FD004 Reproducibility Check

Πραγματοποιήθηκε Restart & Run All του FD004
σε ξεχωριστό directory, χωρίς αντικατάσταση
των εγκεκριμένων frozen artifacts.

| Verification | Result |
|---|---|
| Sequential Cell Execution | 46/46 |
| Frozen Artifact Integrity | 23/23 in each archive |
| Frozen Files Byte Agreement | 16/23 |
| Model Weights Agreement | 6/6 |
| CV Results Agreement | 53/53 |
| Conformal Parameters | IDENTICAL |

Τα 165 CV checkpoints επαναχρησιμοποιήθηκαν
με έλεγχο των αντίστοιχων υπογραφών.

Οι διαφορές στα SHA-256 hashes των αρχείων
.keras οφείλονται σε metadata αποθήκευσης
και runtime-specific object identifiers.

Τα εσωτερικά βάρη των έξι μοντέλων είναι
απολύτως πανομοιότυπα.

Διατηρούνται τα αρχικά frozen artifacts
της Revision 8.

**Αρχεία τεκμηρίωσης:** `r9_3_reproducibility/`

Το official FD004 test set παραμένει ανέγγιχτο.

# End of Revision 9

---

# Revision 10 — Official FD004 Test Evaluation

## 31. R10.1 — Προκαθορισμένο Πρωτόκολλο Αξιολόγησης

Πριν από οποιαδήποτε πρόσβαση στο official FD004 test set,
δημιουργήθηκε και δημοσιεύθηκε το `test_protocol.json`.

Το πρωτόκολλο καθορίζει τις μετρικές, τη σειρά εκτέλεσης,
τους κανόνες escalation και τη διαδικασία bootstrap.

| Verification | Date / Time (Greek local time) |
|---|---|
| Test protocol commit | 26/12/2026 — 21:42:43 |
| Frozen artifact verification | 26/12/2026 — 21:46:31 |
| Official test access | 26/12/2026 — 21:50:49 |

**Protocol commit:** [bbdc58b](https://github.com/melinahou/Agent_1_C-MAPSS/commit/bbdc58b0d3746357617030be948d0c03fc7c0a77)

Επιβεβαιώθηκε επομένως ότι το πρωτόκολλο δημοσιεύθηκε
πριν από την επίσημη αξιολόγηση.

**Σημεία στον κώδικα:** Τμήμα 13.1.

---

## 32. R10.2 — Official Test Evaluation του FD004

Χρησιμοποιήθηκαν αποκλειστικά τα αρχικά frozen artifacts
της Revision 8 και όχι εκείνα του Revision 9 replay.

Πριν από την αξιολόγηση επαληθεύτηκαν και τα 23 SHA-256 hashes
και ελέγχθηκε η συμφωνία των calibration predictions.

| Verification | Result |
|---|---|
| Original Frozen Artifact Integrity | 23/23 PASSED |
| Frozen Models Loaded | 6/6 |
| Calibration Prediction Parity | PASSED |
| Evaluated Engines | 248 |
| Excluded Engines | 0 |
| Short-History Engines | 11 |
| Official Test Evaluations | 1 |

Χρησιμοποιήθηκε ένα endpoint ανά κινητήρα, στον τελευταίο
διαθέσιμο κύκλο. Οι προβλέψεις και τα escalation decisions
αποθηκεύτηκαν πριν από τη φόρτωση των πραγματικών RUL labels.

### 32.1 Τελικά Αποτελέσματα

| Metric | FD004 Official Test |
|---|---:|
| RMSE | 15.2210 |
| MAE | 10.9547 |
| R² | 0.8746 |
| NASA Score | 1322.6684 |
| Nominal Coverage | 90% |
| PICP | 95.16% |
| MPIW | 54.4983 cycles |

### 32.2 Bootstrap Confidence Intervals

Πραγματοποιήθηκε engine-level percentile bootstrap,
με 2.000 επαναλήψεις και random seed 42.

| Metric | 95% Confidence Interval |
|---|---:|
| RMSE | 13.4241–16.9108 |
| MAE | 9.6154–12.2238 |
| R² | 0.8362–0.9071 |
| NASA Score | 870.6487–1858.9728 |
| PICP | 92.34%–97.58% |
| MPIW | 50.8491–58.0863 |

### 32.3 Coverage ανά ζώνη RUL

| RUL Band | Engines | PICP | MPIW |
|---|---:|---:|---:|
| [0,25) | 49 | 100% | 46.27 |
| [25,50) | 30 | 100% | 76.17 |
| [50,75) | 26 | 96.15% | 87.79 |
| [75,100) | 41 | 80.49% | 69.99 |
| [100,126) | 102 | 97.06% | 37.36 |

Η συνολική εμπειρική κάλυψη υπερβαίνει τον ονομαστικό
στόχο του 90%. Η χαμηλότερη κάλυψη στη ζώνη 75–100
καταγράφεται ως περιορισμός.

### 32.4 Escalation Analysis

| Metric | Result |
|---|---:|
| Critical Engines | 79 |
| Escalated Engines | 132 |
| Missed Critical Engines | 0 |
| False Alarms | 53 |
| Precision | 59.85% |
| Recall | 100% |
| Escalation Rate | 53.23% |

| Trigger | Engines |
|---|---:|
| Warning only | 100 |
| High uncertainty only | 2 |
| Both rules | 30 |
| No escalation | 116 |

Ο συνδυαστικός κανόνας εντόπισε και τους 79 κρίσιμους
κινητήρες στο συγκεκριμένο test sample.

Ο κανόνας high_uncertainty πρόσθεσε δύο false alarms,
χωρίς να εντοπίσει επιπλέον κρίσιμους κινητήρες έναντι
του warning rule.

Τα αποτελέσματα καταγράφονται χωρίς τροποποίηση
των escalation thresholds.

### 32.5 Αξιολόγηση Σύντομων Ιστορικών

| Metric | Short Histories (<30 cycles) |
|---|---:|
| Evaluated Engines | 11 |
| RMSE | 9.2908 |
| MAE | 4.0197 |
| R² | -40.7782 |
| NASA Score | 10.5994 |
| PICP | 100% |
| MPIW | 18.8499 |
| Critical Engines | 0 |
| False Alarms | 1 |

Το αρνητικό R² της συγκεκριμένης υποομάδας συνδέεται
με την ιδιαίτερα περιορισμένη διακύμανση του πραγματικού
capped RUL, καθώς 9 από τους 11 κινητήρες έχουν RUL 125.

Δεν υπήρχαν κρίσιμοι κινητήρες στην υποομάδα,
οπότε το recall δεν ορίζεται.

**Σημεία στον κώδικα:** Τμήματα 13.2–13.5.

---

## 33. R10.3 — Συγκριτική Αξιολόγηση FD001 και FD004

Τα αποτελέσματα του FD001 αντλήθηκαν από τα ήδη εγκεκριμένα
αρχεία, χωρίς νέα εκπαίδευση ή αξιολόγηση.

| Dataset | Stage | Engines | RMSE | MAE | R² | PICP | MPIW |
|---|---|---:|---:|---:|---:|---:|---:|
| FD001 | CV | 80 | 15.77 ± 1.72 | 12.10 | 0.8513 | — | — |
| FD001 | Calibration | 20 | 14.70 | 11.53 | 0.8745 | 95% | 40.52 |
| FD001 | Test | 100 | 13.05 | 9.59 | 0.8940 | 96% | 43.14 |
| FD004 | CV | 199 | 13.76 ± 0.78 | 9.16 | 0.8848 | — | — |
| FD004 | Calibration | 50 | 21.75 | 14.96 | 0.7182 | 92% | 54.18 |
| FD004 | Test | 248 | 15.22 | 10.95 | 0.8746 | 95.16% | 54.50 |

Ο FD004 εμφανίζει υψηλότερο test RMSE και μεγαλύτερο μέσο
πλάτος διαστήματος πρόβλεψης συγκριτικά με τον FD001.

Οι διαφορές μεταξύ CV, calibration και test ερμηνεύονται
λαμβάνοντας υπόψη τις διαφορετικές διαδικασίες δειγματοληψίας
και τα διαφορετικά μεγέθη των evaluation samples.

Τα συνολικά NASA scores δεν είναι άμεσα συγκρίσιμα,
καθώς εξαρτώνται και από τον αριθμό των προβλέψεων.

**Σημείο στον κώδικα:** Τμήμα 13.6.

---

## 34. Συνολική Κατάσταση της Revision 10

Ολοκληρώθηκαν:

- Η δημοσίευση του προκαθορισμένου test protocol.
- Η επαλήθευση των 23 αρχικών frozen artifacts.
- Η μοναδική επίσημη αξιολόγηση του FD004.
- Η ανάλυση conformal coverage και escalation.
- Η ξεχωριστή αξιολόγηση των 11 σύντομων ιστορικών.
- Τα 2.000 engine-level bootstrap repetitions.
- Η συγκριτική αξιολόγηση FD001 και FD004.
- Η εξαγωγή έξι επιστημονικών διαγραμμάτων σε PNG, PDF και SVG.
- Η επαλήθευση των 38 εξαγόμενων αρχείων με SHA-256 hashes.

**Αρχεία τεκμηρίωσης:**

- `test_protocol.json`
- `Agent_1_C-MAPSS_FD004.ipynb`
- `cmapss_results_fd004/official_test/`

**Σημεία στον κώδικα:** Τμήματα 13.7–13.8.

Δεν πραγματοποιήθηκε επανεκπαίδευση, recalibration,
threshold optimization ή τροποποίηση των frozen artifacts.

Η επίσημη αξιολόγηση του Agent 1 έχει ολοκληρωθεί
και στα δύο datasets, FD001 και FD004.

# End of Revision 10
