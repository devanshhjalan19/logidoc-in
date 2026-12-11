# LogiDoc-IN Dataset — Synthetic Indian Road-Freight Documents & GST Compliance Labels

**LogiDoc-IN Dataset** is a privacy-safe, code-verified synthetic dataset of Indian road-freight documents paired with strict 22-field JSON extractions and 7 deterministic GST / E-Way-Bill compliance flags, engineered using **Adaption Labs** (`Visualize` → `Expand Your Dataset`) for the **Adaption × HackCulture Adaptive Intelligence Challenge**.

## Dataset Versions & Adaption Labs Pipeline

| Split / Version | Rows | Document Types Covered | How It Was Built | Adaption Visualize Link |
| :--- | :---: | :--- | :--- | :--- |
| **`v5_train`** (base) | 16,100 | `freight_invoice`, `lorry_receipt`, `hire_invoice`, `eway_bill` | Code-generated synthetic Indian layouts + deterministic gold labels | [Chart #1](https://adaptionlabs.ai/app/chat/visualize/e728a17d-3c01-43b3-b96e-3be59d40b241) · [Chart #2](https://adaptionlabs.ai/app/chat/visualize/77006d53-2f3d-4f7d-995b-e35c28bb6776) |
| **`v5_train` Augmented** | 22,928 | All 4 types (English + Hindi + Marathi + India-English) | Adaption **Expand Your Dataset** (+2k Same Task, +10% Hindi, +10% Marathi, +10% India-English; 100% JSON schema intact) | — |
| **`v7_complete_sft` (Flagship)** | 13,599 → **14,549** | `freight_invoice` (6,230), `hire_invoice` (4,266 / 31.4%), `lorry_receipt` (2,176), `eway_bill` (927) + 950 Adaption Same-Task rows | Engineered to close both Visualize blind spots (`hire_invoice` 14%→31%, `INVALID_GSTIN_TRANSPORTER` 9× boost) + 400 `doc_no` disambiguation rows, then expanded via Adaption **Expand** | [Chart #3](https://adaptionlabs.ai/app/chat/visualize/4b5e158c-f093-4d86-bb2f-6938f2839b0d) |
| **`real_sanity_6`** | 6 | Anonymized mirrors of 6 real Indian invoice layouts (Tally, Corporate Buyer, JCB Working Sheet) | 100% synthetic values; 100% Rules v2 verified | — |
| **`logidoc_bench_v1`** | 1,140 | 11 stress slices | Independent seeds, zero overlap with training | — |

## Privacy & Leakage Verification
Zero train/test overlap across exact text, entity fingerprints, and GSTINs. 100% synthetic (zero real customer or business data). Released under **Apache-2.0** by **Devanshh Jalan** (`Devanshh19`).
