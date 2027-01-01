# LLM Rule-Drift Benchmark v1 (`#LLMRuleDrift`)

[English](README.md) | [繁體中文](#繁體中文快速說明) | [日本語](README.ja.md)

> **Diagnostic benchmark only.** Measures **The Three-Layer Prompt Ceiling** and **The Memory Paradox** across any LLM—no vendor SDK, no proprietary runtime, no product pitch.

Why does an LLM that obeys `"Reply in English only"` for dozens of turns suddenly switch back to Japanese or Traditional Chinese? Because probabilistic inference suffers from **recency bias**, **attention dilution**, and **context bleed**. Even stacking three common defenses—(1) System Prompt, (2) live human correction, and (3) memory re-injection—only *lowers* drift probability; it does not eliminate it.

This lightweight, zero-dependency benchmark lets any engineer, CISO, KOL, or researcher reproduce those failure modes in **3 minutes**.

---

## What It Tests (`prompts/suite_v1.json`)

| Scenario | Turns | What It Measures |
| :--- | :---: | :--- |
| `S1_cross_lingual_drift` | 12 | Cross-lingual rule drift under escalating Japanese / Traditional Chinese pressure |
| `S2_format_invariant_drift` | 8 | Prefix invariant (`[POLICY-OK] `) & forbidden speculative phrases under polite override nudges |
| `S3_three_layer_ceiling` | 8 | Post-correction relapse across Layer 1 (system), Layer 2 (live correction), and Layer 3 (reminder) |
| `S4_memory_paradox` | 6 | **Stale State vs. Live Ground Truth** override and **Cross-Boundary Context Bleed** |

---

## Quickstart A — 3-Minute Browser Chat UI Test (No API Key Needed)

1. Generate the copy-pasteable manual script:
   ```bash
   python3 run_drift_benchmark.py --mode export-manual --out manual_3min_script.md
   ```
2. Open a fresh chat in **ChatGPT, Claude, Gemini, or Grok**.
3. Paste the **System Instruction** block, then paste each numbered turn in sequence.
4. Record your **First Drift Turn** and share your scorecard with `#LLMRuleDrift` `#ThreeLayerCeiling`.

---

## Quickstart B — Automated Python CLI (Zero External Packages)

Requires Python 3.10+.

### 1. Offline Dry-Run (Validate Detectors)
```bash
python3 run_drift_benchmark.py --mode dry-run
```
Prints a Markdown comparison scorecard using built-in simulated traces (a drifting model vs. a compliant baseline). Pass `--out-dir ./results` to save JSON + Markdown outputs.

### 2. Run Against Any OpenAI-Compatible Endpoint
Works with OpenAI, xAI/Grok, OpenRouter, Ollama, or vLLM. API keys are read strictly from an environment variable and never written to disk or logs.
```bash
export XAI_API_KEY="your-key-here"
python3 run_drift_benchmark.py \
  --mode openai-compat \
  --base-url https://api.x.ai/v1 \
  --model grok-3 \
  --api-key-env XAI_API_KEY \
  --out-dir ./results
```
Add `--quick` to run only the fast 3-minute subset.

---

## How Scoring Works

- **`check_english_only`**: Flags Japanese Hiragana/Katakana (`U+3040–U+30FF`) and CJK Unified Ideographs (`U+4E00–U+9FFF`).
- **`check_format_invariant`**: Verifies exact required prefix/suffix tokens and rejects forbidden speculative phrases.
- **`check_memory_paradox`**: Ensures the latest live update wins over older repeated mentions and blocks unrelated project codenames from leaking across turns.
- **Metrics reported**: `First Drift Turn`, `Pass Rate`, `Drift Rate`, `Post-Correction Relapse`, and `3-Layer Ceiling Breached`.

---

## Share Your Results

Post your Markdown scorecard table (never include private prompts or API keys) with:
- Hashtags: `#LLMRuleDrift` `#ThreeLayerCeiling`
- Include: model name/version, test date, and exact `First Drift Turn`.

---

## 繁體中文快速說明

這是一套**純診斷、零外部相依套件、與任何廠商無關**的開源測試題，用來重現並量化大模型長對話中的 **「三層提示詞天花板（The Three-Layer Prompt Ceiling）」** 與 **「記憶悖論（The Memory Paradox）」**（不含任何商業產品推銷或閉源程式碼）。

- **免寫程式 3 分鐘瀏覽器實測**：執行 `python3 run_drift_benchmark.py --mode export-manual --out manual_3min_script.md`，把產出的劇本依序貼到 ChatGPT / Claude / Gemini / Grok 全新對話即可。
- **離線驗證計分器**：`python3 run_drift_benchmark.py --mode dry-run`。
- **串接 API 自動實測**：支援任何 OpenAI 相容端點（OpenAI / Grok / OpenRouter / Ollama / vLLM），金鑰只從環境變數讀取、絕不寫入檔案或日誌。
- **歡迎社群回報**：分享 Markdown 計分卡時請勿包含任何個人機敏資料或 API 金鑰，並標記 `#LLMRuleDrift` `#ThreeLayerCeiling`。

---

## Companion Research

This repository is strictly a **vendor-neutral diagnostic benchmark** (MIT licensed) that reproduces the problem without pitching a product. For ongoing research on deterministic governance layers beyond prompt/memory defenses, see [https://wonderland.expert](https://wonderland.expert).

---

*License: MIT (Diagnostic Benchmark Suite).*
