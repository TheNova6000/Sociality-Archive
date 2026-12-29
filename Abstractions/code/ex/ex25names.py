"""EX25: which ClusBench tables may be opened. Card C44, sections 2 and 5. Only names; decided before any table was read.   Self-check: ex25names.py
BLOCKED: our nine real sets, their relatives, and every table that shares its source with a set of the Gagolewski benchmark, held-out ones included (by name). SAME: names that come from one source; one of them is used.
Sources are cut in two halves by a hash of the source's name. Half A may be opened. Half B stays closed for a later test."""
import hashlib
AT = '4af2fb22bb5db0b3c854f06429550bf43a53f149'      # the version of the repository
ALL = [
 'AI4I 2020 Predictive Maintenance Dataset', 'Abalone', 'Absenteeism at work', 'Acute Inflammations', 'Algerian Forest Fires', 'Annealing', 'Anuran Calls (Family)', 'Anuran Calls (Genus)',
 'Anuran Calls (Species)', 'Auction Verification', 'Audiology (Standardized)', 'Autism Screening Adult', 'Autistic Spectrum Disorder Screening Data for Children  ', 'Balloons', 'Bank Marketing', 'Blood Transfusion Service Center',
 'Breast Cancer Coimbra', 'Breast Cancer Wisconsin (Prognostic)', 'COVID-19 Surveillance', 'Cardiotocography', 'Cervical Cancer Behavior Risk', 'Chronic Kidney Disease', 'Cirrhosis Patient Survival Prediction', 'Credit Approval',
 'Cylinder Bands', 'DARWIN', 'Dry Bean', 'EEG Eye State', 'Early Stage Diabetes Risk Prediction', 'Echocardiogram', 'Estimation of Obesity Levels', 'Fertility',
 'Glass Identification', 'Glioma Grading Clinical and Mutation Features', 'HCV data', 'HTRU2', 'Heart Disease', 'Heart Failure Clinical Records', 'Higher Education Students Performance Evaluation', 'Horse Colic',
 'ILPD (Indian Liver Patient Dataset)', 'Lenses', 'Lung Cancer', "MONK's Problems", 'Maternal Health Risk', 'Mice Protein Expression', 'Musk (Version 1)', 'Musk (Version 2)',
 'Myocardial infarction complications', 'NATICUSdroid (Android Permissions)', 'NHANES 2013-2014 Age Prediction Subset', 'Online Shoppers Purchasing Intention Dataset', 'Phishing Websites', "Predict Students' Dropout and Academic Success", 'Primary Tumor', 'Raisin',
 'Regensburg Pediatric Appendicitis', 'Rice (Cammeo and Osmancik)', 'Risk Factor Prediction of Chronic Kidney Disease', 'SUPPORT2', 'Secondary Mushroom', 'Shuttle Landing Control', 'Steel Plates Faults', 'Student Performance',
 'Student Performance on an Entrance Examination', 'Taiwanese Bankruptcy Prediction', 'Tennis Major Tournament Match Statistics', 'Thoracic Surgery Data', 'User Knowledge Modeling', 'Vertebral Column', 'Website Phishing', 'adult',
 'agaricus_lepiota', 'allbp', 'allhyper', 'allrep', 'analcatdata_asbestos', 'analcatdata_authorship', 'analcatdata_bankruptcy', 'analcatdata_boxing1',
 'analcatdata_boxing2', 'analcatdata_creditscore', 'analcatdata_cyyoung8092', 'analcatdata_cyyoung9302', 'analcatdata_dmft', 'analcatdata_fraud', 'analcatdata_germangss', 'analcatdata_japansolvent',
 'analcatdata_lawsuit', 'ann_thyroid', 'appendicitis', 'auto_insurance_symboling', 'backache', 'balance_scale', 'banana', 'banknote',
 'biodeg', 'biomed', 'breast_cancer', 'breast_cancer_wisconsin_diagnostic', 'breast_cancer_wisconsin_original', 'bupa', 'calendarDOW', 'car_evaluation',
 'cars', 'churn', 'clean1', 'clean2', 'cloud', 'collins', 'confidence', 'congressional_voting_records',
 'contraceptive_method', 'corral', 'credit_approval_australia', 'credit_approval_germany', 'dermatology', 'dna', 'ecoli', 'flags',
 'forest', 'glass2', 'haberman', 'hayes_roth', 'heart_disease_cleveland', 'hepatitis', 'horse_colic_lesion_type', 'ionosphere',
 'iris', 'irish', 'isolet', 'krkopt', 'labor', 'led24', 'led7', 'letter',
 'lupus', 'lymphography', 'magic', 'mammography', 'mfeat_factors', 'mfeat_fourier', 'mfeat_karhunen', 'mfeat_morphological',
 'mfeat_pixel', 'mfeat_zernike', 'mofn_3_7_10', 'molecular_biology_promoters', 'monk1', 'monk3', 'movement_libras', 'mushroom',
 'mux6', 'new_thyroid', 'nursery', 'oliveoil', 'oliveoil2', 'optdigits', 'page_blocks', 'parkinsons',
 'pendigits', 'penguins', 'phoneme', 'postoperative_patient_data', 'prnn_crabs', 'prnn_synth', 'ring', 'saheart',
 'satimage', 'schizo', 'seeds', 'segmentation', 'smartphone', 'sonar', 'soybean', 'spambase',
 'spect', 'spectf', 'splice', 'tae', 'texture', 'threeOf9', 'tic_tac_toe', 'titanic',
 'tokyo1', 'twonorm', 'vehicle', 'votes', 'vowel', 'waveform_21', 'waveform_40', 'wine_quality_red',
 'wine_quality_white', 'wine_recognition', 'xd6', 'yeast', 'zoo']
BLOCKED = {'our nine': ['iris', 'wine_recognition', 'breast_cancer_wisconsin_diagnostic', 'breast_cancer_wisconsin_original', 'Breast Cancer Wisconsin (Prognostic)', 'optdigits', 'seeds', 'Glass Identification', 'ecoli', 'yeast', 'penguins'],
 'relatives': ['pendigits', 'mfeat_factors', 'mfeat_fourier', 'mfeat_karhunen', 'mfeat_morphological', 'mfeat_pixel', 'mfeat_zernike', 'breast_cancer', 'Breast Cancer Coimbra', 'glass2', 'irish'],
 'source or name shared with the benchmark': ['sonar', 'ionosphere', 'segmentation', 'satimage', 'ring']}
SAME = {'thyroid': ['allbp', 'allhyper', 'allrep', 'ann_thyroid', 'dis', 'new_thyroid'], 'musk1': ['Musk (Version 1)', 'clean1'], 'musk2': ['Musk (Version 2)', 'clean2'], 'monk': ["MONK's Problems", 'monk1', 'monk3'], 'anuran': ['Anuran Calls (Family)', 'Anuran Calls (Genus)', 'Anuran Calls (Species)'],
 'autism': ['Autism Screening Adult', 'Autistic Spectrum Disorder Screening Data for Children  '], 'crx': ['Credit Approval', 'credit_approval_australia'], 'heart': ['Heart Disease', 'heart_disease_cleveland'], 'colic': ['Horse Colic', 'horse_colic_lesion_type'], 'mushroom': ['agaricus_lepiota', 'mushroom'], 'votes': ['congressional_voting_records', 'votes'],
 'waveform': ['waveform_21', 'waveform_40'], 'led': ['led7', 'led24'], 'splice': ['dna', 'splice'], 'spect': ['spect', 'spectf'], 'cyyoung': ['analcatdata_cyyoung8092', 'analcatdata_cyyoung9302'], 'boxing': ['analcatdata_boxing1', 'analcatdata_boxing2'], 'oliveoil': ['oliveoil', 'oliveoil2'], 'wine quality': ['wine_quality_red', 'wine_quality_white'],
 'kidney': ['Chronic Kidney Disease', 'Risk Factor Prediction of Chronic Kidney Disease']}
number = lambda s: int(hashlib.sha256(s.encode()).hexdigest(), 16)
def halves():
    out = {n for v in BLOCKED.values() for n in v}; src = {n: s for s, v in SAME.items() for n in v}; G = {}
    for n in ALL:
        if n not in out: G.setdefault(src.get(n, n), []).append(n)
    H = {'A': [], 'B': []}
    for s in sorted(G): H['AB'[number(s) % 2]].append(min(G[s], key=number))
    return H
if __name__ == '__main__':
    H = halves(); out = {n for v in BLOCKED.values() for n in v}; missing = [n for n in [*out, *(n for v in SAME.values() for n in v)] if n not in ALL]; print('names', len(ALL), 'blocked', len(out), 'half A', len(H['A']), 'half B', len(H['B']), 'not in the list', missing); assert not out & {*H['A'], *H['B']} and not set(H['A']) & set(H['B']); print(H['A'])
