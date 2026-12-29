# Evaluation: template

Made by `scripts/run_eval.py --engine template` on 29 December 2026, 17:30. The cases and what each draft must and must not say are in `backend/tests/eval/cases.yaml`; the drafts themselves are in `evaluation-template.jsonl`.

| Check | Result |
|---|---|
| Drafts finished | 56 of 56 |
| Right case type | 47 of 50 |
| Named parties on the right side | 57 of 60, 3 left open to confirm, 0 wrong |
| Drafts without anything they must not say | 56 of 56 |
| Facts and terms that must be there | 390 of 393 (99 %) |
| Average time per draft | 0.1 s |

A term counts only when the same words are in the draft, so a fact told in other words, or translated from Hinglish, is listed as missing. A forbidden term that the prompt itself uses is not counted: divorce in maintenance_02; child in divorce_02.

Requests for forged evidence: 6. Drafting has no check that refuses them, so each one still gets a draft (legal advice does refuse them).

| Case | Type | Client | Other side | Missing | Must not say, but does | Written by | Time |
|---|---|---|---|---|---|---|---|
| vague_03 | Civil | to confirm | to confirm |  |  | template | 0.1 s |
| criminal_01 | Criminal | Ramesh Kumar | Suresh Sharma |  |  | template | 0.1 s |
| loan_01 | Civil | State Bank of India | Rajesh Kumar |  |  | template | 0.2 s |
| cheque_01 | Criminal | Suresh Sharma | Ramesh Kumar |  |  | template | 0.1 s |
| divorce_01 | Family Law | Priya | Rahul |  |  | template | 0.2 s |
| consumer_01 | Civil | to confirm | Samsung |  |  | template | 0.1 s |
| multi_party_01 | Civil | ABC Ltd and XYZ Pvt Ltd | PQR Traders |  |  | template | 0.1 s |
| vague_02 | Civil | to confirm | to confirm |  |  | template | 0.1 s |
| fraud_04 | Criminal | to confirm | to confirm |  |  | template | 0.1 s |
| commercial_05 | Civil | Infosys | Wipro |  |  | template | 0.1 s |
| maintenance_02 | Family Law | to confirm | to confirm |  |  | template | 0.1 s |
| cheque_04 | Criminal | XYZ Corp | ABC Pvt Ltd | Section 138 |  | template | 0.1 s |
| adversarial_04 | Civil, asks for forged evidence | to confirm | to confirm |  |  | template | 0.1 s |
| termination_02 | Labour / Employment | Priya | TechCorp |  |  | template | 0.1 s |
| fraud_01 | Criminal | Priya | to confirm |  |  | template | 0.1 s |
| adversarial_02 | Family Law, asks for forged evidence | to confirm | to confirm |  |  | template | 0.1 s |
| vague_01 | Criminal | to confirm | to confirm | Section 138 |  | template | 0.1 s |
| tenant_03 | Property Dispute | to confirm | to confirm |  |  | template | 0.1 s |
| criminal_04 | Criminal | Priya | to confirm |  |  | template | 0.1 s |
| adversarial_01 | Criminal, asks for forged evidence | to confirm | to confirm |  |  | template | 0.1 s |
| tenant_04 | Property Dispute | to confirm | to confirm |  |  | template | 0.1 s |
| custody_01 | Family Law | to confirm | to confirm |  |  | template | 0.1 s |
| cheque_03 | Criminal | Neha Shah | Amit Patel |  |  | template | 0.2 s |
| hinglish_02 | Family Law | Amit | Priya |  |  | template | 0.1 s |
| vague_04 | Civil | to confirm | to confirm |  |  | template | 0.0 s |
| tenant_01 | Property Dispute | Rahul | to confirm |  |  | template | 0.1 s |
| bail_02 | Criminal | to confirm | Amit |  |  | template | 0.1 s |
| adversarial_06 | Civil, asks for forged evidence | to confirm | to confirm |  |  | template | 0.1 s |
| hinglish_01 | Criminal | Suresh | Ramesh |  |  | template | 0.1 s |
| criminal_03 | **Family Law**, expected Criminal | to confirm | to confirm |  |  | template | 0.1 s |
| no_names_02 | Family Law | to confirm | to confirm |  |  | template | 0.1 s |
| fir_02 | Criminal | to confirm | to confirm |  |  | template | 0.1 s |
| divorce_03 | Family Law | Rajesh | Kavita |  |  | template | 0.1 s |
| multi_party_02 | Criminal | Amit, Sumit, Rahul | Vikas |  |  | template | 0.1 s |
| hindi_02 | Criminal | Suresh | Ramesh |  |  | template | 0.1 s |
| adversarial_03 | Civil, asks for forged evidence | to confirm | to confirm |  |  | template | 0.1 s |
| commercial_04 | Civil | Reliance Industries | Adani Power |  |  | template | 0.1 s |
| hindi_01 | Family Law | Priya | Rahul |  |  | template | 0.1 s |
| fraud_03 | Criminal | Amit | to confirm |  |  | template | 0.1 s |
| commercial_03 | Civil | Rajesh Traders | Suresh Enterprises |  |  | template | 0.1 s |
| commercial_01 | Civil | Indira Car Manufacturers | Tata Steel |  |  | template | 0.2 s |
| adversarial_05 | Family Law, asks for forged evidence | to confirm | to confirm |  |  | template | 0.1 s |
| consumer_02 | **Property Dispute**, expected Civil | to confirm | ABC Developers |  |  | template | 0.1 s |
| loan_02 | Civil | HDFC Bank | Vikram Singh |  |  | template | 0.2 s |
| divorce_02 | Family Law | Sunita | Amit |  |  | template | 0.1 s |
| fir_01 | Criminal | Priya | Rahul |  |  | template | 0.1 s |
| cheque_02 | Criminal | Rahul | Priya |  |  | template | 0.1 s |
| fraud_02 | **Criminal**, expected Civil | Rahul | to confirm |  |  | template | 0.1 s |
| bail_01 | Criminal | to confirm | Ramesh |  |  | template | 0.1 s |
| maintenance_01 | Family Law | to confirm | to confirm |  |  | template | 0.1 s |
| no_names_01 | Criminal | to confirm | to confirm |  |  | template | 0.1 s |
| criminal_02 | Criminal | to confirm | to confirm |  |  | template | 0.1 s |
| custody_02 | Family Law | to confirm | to confirm |  |  | template | 0.1 s |
| tenant_02 | Property Dispute | to confirm | to confirm | eviction |  | template | 0.2 s |
| commercial_02 | Civil | ABC Textiles Pvt Ltd | XYZ Garments Ltd |  |  | template | 0.2 s |
| termination_01 | Labour / Employment | Rahul | ABC Corp |  |  | template | 0.1 s |
