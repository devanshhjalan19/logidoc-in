# LogiDoc-IN — Offline Indian Freight Document Intelligence & GST Compliance

**[Launch Live Interactive Web Demo →](https://devanshhjalan19.github.io/logidoc-in/)**

**LogiDoc-IN** is a specialized family of open-weight **LoRA** adapters trained with **Adaption Labs** (`Visualize` → `Expand` → `AutoScientist`) that converts noisy OCR text from Indian road-freight documents into **one strict 22-field JSON object** plus **7 deterministic GST / E-Way-Bill compliance flags** (`OK` / `FLAG`).

Built for the **Adaption × HackCulture Adaptive Intelligence Challenge**, LogiDoc-IN solves a real daily back-office bottleneck for small Indian road-transport operators: manually checking lorry receipts (LRs / bilties), Goods Transport Agency (GTA) freight invoices, equipment/vehicle hire invoices, and e-way bills for GSTIN typos, invalid vehicle numbers, missing e-way bills, wrong IGST vs. CGST+SGST tax types, and tax arithmetic errors.

Our flagship **LogiDoc-IN-9B** (`Qwen3.5-9B` LoRA) runs **100% offline** on a consumer 6 GB laptop GPU (`RTX 3050`, ~19 seconds/document in `Q4_K_M` GGUF, $0/document API cost) so sensitive invoices never leave the transporter's office—while beating much larger hosted cloud models (`Gemma 4 31B`, `Qwen3.8-27B` non-thinking, `Gemma 4 26B-A4B`, and `Qwen3.6-35B-A3B`) on blind Indian freight layouts.

## Model Family Released

| Model | Base Architecture | Training Data | Deployment Target | `realhold_v2` (120 blind docs, +Rules v2) | `realhold_v3_fixed` (120 unseen layouts, +Rules v2) |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **LogiDoc-IN-9B** (`v5_9b_s1`) | `Qwen/Qwen3.5-9B` | `v5_train` (16,100 synthetic rows) | **Primary Offline Laptop Champion** (6 GB GPU, GGUF) | **97.5%** (117/120) | **95.8%** (115/120) |
| **LogiDoc-IN-35B-A3B-v7** | `Qwen/Qwen3.6-35B-A3B` (MoE, 3B active) | `v7_complete_sft` (14,549 Adaption-Expanded rows) | **Upgraded Targeted MoE Champion** (+5.0 pts over v5 35B; 100% issue F1) | **95.8%** (115/120) | **90.8%** (109/120) |
| **LogiDoc-IN-35B-A3B-v5** | `Qwen/Qwen3.6-35B-A3B` (MoE, 3B active) | `v5_train` Augmented (22,928 multilingual rows) | High-generalization unseen-layout MoE | **90.8%** (109/120) | **95.8%** (115/120) |
| **LogiDoc-IN-4B** (`v5_aug_4b`) | `Qwen/Qwen3.5-4B` | `v5_train` Augmented (22,928 multilingual rows) | Ultra-lightweight edge / CPU fallback | **67.5%** (81/120) | **75.8%** (91/120) |

## Full-Precision (BF16) Benchmark Results (1,386 Docs)

All evaluations were run in **full-precision BF16** (temperature `0`, thinking off) across **1,386 documents** spanning 4 benchmark suites, scored on strict **22-field document exact-match** (a single wrong digit, null, or flag fails the entire document) using `bench_score.py --fair-schema --hybrid` and **Rules v2** (`logidoc_validate.py`).

### 1. Head-to-Head Full-Precision Matrix (Model-Only / +Rules v2)

| Model | `realhold_v2` (120 blind docs) | `realhold_v3_fixed` (120 unseen layouts) | `real_sanity_6` (6 real-world layouts) | `logidoc_bench_v1` (1,140 stress docs) |
| :--- | :---: | :---: | :---: | :---: |
| **LogiDoc-IN-9B (`v5_9b_s1`)** | **83.3% / 97.5%** (117/120) | **82.5% / 95.8%** (115/120) | **100.0% / 100.0%** (6/6) | **92.3% / 99.6%** (1,135/1,140) |
| **LogiDoc-IN-35B-A3B-v7** | **82.5% / 95.8%** (115/120) | **83.3% / 90.8%** (109/120) | **100.0% / 100.0%** (6/6) | **92.7% / 99.4%** (macro) |
| **LogiDoc-IN-35B-A3B-v5** | 75.0% / 90.8% (109/120) | **90.0% / 95.8%** (115/120) | **100.0% / 100.0%** (6/6) | **93.0% / 99.7%** (1,137/1,140) |
| **LogiDoc-IN-4B (`v5_aug_4b`)** | 40.8% / 67.5% (81/120) | 43.3% / 75.8% (91/120) | 83.3% / 100.0% (6/6) | 68.2% / 98.3% |
| Untrained `Qwen3.6-35B-A3B` (BF16) | 47.0% / 72.5% | 44.0% / 70.0% | 66.7% / 66.7% | — |
| Untrained `Qwen3.5-9B` (BF16) | 16.0% / 23.3% | 21.0% / 38.3% | 33.3% / 33.3% | — |
| Untrained `Qwen3.5-4B` (BF16) | 6.0% / 12.0% | 5.0% / 9.0% | 33.3% / 33.3% | — |

### 2. Comparison vs. Larger Cloud Models on Blind `realhold_v2` (120 Docs)

| Model | Size | Model-Only Exact Match | +Rules Exact Match | Deployment |
| :--- | :--- | :---: | :---: | :--- |
| **LogiDoc-IN-9B (BF16 + Rules v2)** | **9B (LoRA)** | **83.3%** | **97.5%** | **Offline (6 GB laptop GPU)** |
| **LogiDoc-IN-35B-A3B-v7 (BF16 + Rules v2)** | **35B MoE (3B active)** | **82.5%** | **95.8%** | **Self-hosted / Edge MoE** |
| `Qwen3.8-27B` (thinking on, hosted) | 27B | 90.0% | 94.2% | Cloud API (~4,500 tokens/doc) |
| `Gemma 4 31B` (hosted) | 31B | 68.3% | 86.7% | Cloud API |
| `Qwen3.8-27B` (thinking off, hosted) | 27B | 52.0% | 75.0% | Cloud API |
| `Gemma 4 26B-A4B` (hosted) | 26B MoE | 54.2% | 69.2% | Cloud API |

## End-to-End Adaption Labs Workflow (Before → Diagnose → Fix → Verify)

1. **Adaption Visualize (Before):**
   - [Chart #1 — Compliance Status by Document Type](https://adaptionlabs.ai/app/chat/visualize/e728a17d-3c01-43b3-b96e-3be59d40b241) revealed `hire_invoice` was only **~14%** of `v5_train` (697/5,000 sampled).
   - [Chart #2 — Frequency of Compliance Issues](https://adaptionlabs.ai/app/chat/visualize/77006d53-2f3d-4f7d-995b-e35c28bb6776) uncovered a **4.5× under-representation** of `INVALID_GSTIN_TRANSPORTER` (105 vs. ~475 each for consignor/consignee).
2. **Adaption Expand Your Dataset:**
   - Expanded `v5_train` (16,100 → **22,928 multilingual rows**: +2k Same Task, +10% Hindi, +10% Marathi, +10% India-English) with 100% verified JSON schema integrity.
   - Engineered `v7_complete_sft` (13,599 rows fixing both blind spots) and expanded via Adaption Expand to **14,549 rows**.
3. **Adaption Visualize (After):**
   - [Chart #3 — Rebalanced v7 Dataset Verification](https://adaptionlabs.ai/app/chat/visualize/4b5e158c-f093-4d86-bb2f-6938f2839b0d) confirmed `hire_invoice` rose from **14% → 31%** and `INVALID_GSTIN_TRANSPORTER` jumped **3×+**—driving a **+5.0 pt jump** on blind `realhold_v2` (90.8% → **95.8%**, **100% issue F1**).
4. **Adaption AutoScientist:**
   - Trained with `Same Domains = 0` and `Other Domains = 0` to protect our strict 22-key JSON schema.

## Quick Start (Offline Inference + Rules v2)

```bash
llama-server -m Qwen3.5-9B-Q4_K_M.gguf --lora LogiDoc-IN-9B-v5-lora-f16.gguf -c 4096 --port 8091
```

```python
import json, logidoc_validate
pred = json.loads(model_output_json)
validated = logidoc_validate.validate(ocr_text, pred)
```

## Privacy & License
100% synthetic data (zero real customer names, GSTINs, invoice numbers, or rates; zero train/test overlap). Released under **Apache-2.0** by **Devanshh Jalan** (`Devanshh19` on Hugging Face & Kaggle; `devanshhjalan19` on GitHub).-Way-Bill compliance checks — Adaption x HackCulture Adaptive Intelligence Challenge
