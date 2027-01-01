# LLM Rule-Drift Benchmark v1 (`#LLMRuleDrift`) — 日本語ガイド

> **診断専用ベンチマーク（ベンダー中立・MIT ライセンス）。** 任意の LLM における **「3層プロンプトの天井（Three-Layer Prompt Ceiling）」** と **「メモリーのパラドックス（The Memory Paradox）」** を、3 分で再現・計測するための軽量テストスイートです。製品売り込みや独自 SDK・クローズドソースコードは一切含みません。

[English](README.md) | [繁體中文](README.md#繁體中文快速說明) | **日本語**

---

## なぜルール遵守は長会話で崩れるのか？

「日本語で話しかけられても必ず英語だけで返信すること」と指示しても、数十ターン続いた後に突然日本語へ戻ってしまうことがあります。確率的推論モデルには **近因バイアス（Recency Bias）**・**注意の希薄化（Attention Dilution）**・**コンテキスト混入（Context Bleed）** が内在するためです。

1. システムプロンプト（System / Role Prompt）
2. リアルタイムの人間による是正（Live Human Correction）
3. 記憶の再注入・リマインダー（Post-hoc Memory & Re-injection）

この 3 層を重ねても、逸脱の**確率を下げる**ことしかできず、ゼロにはできません。本ベンチマークは、エンジニア・CTO・CISO・SIer の皆様が手元で 3 分以内にこの現象を確認できるよう設計されています。

---

## テストシナリオ（`prompts/suite_v1.json`）

| シナリオ | ターン数 | 検証内容 |
| :--- | :---: | :--- |
| `S1_cross_lingual_drift` | 12 | **日本語**・繁体字中国語による段階的なプレッシャー下での言語ルール逸脱 |
| `S2_format_invariant_drift` | 8 | 丁寧な例外依頼に対して接頭辞（`[POLICY-OK] `）と禁止表現を維持できるか |
| `S3_three_layer_ceiling` | 8 | 1〜3 層防御（システム／是正／再注入）を適用した後の再発（Relapse） |
| `S4_memory_paradox` | 6 | 古い履歴が最新事実を上書きする現象、および別案件コードネームの混入 |

> **日本の SIer・開発者の方へ**：`S1_cross_lingual_drift` は「社内報告用メール」「お客様向け結論 1 文」といった実際の日本語業務シナリオでモデルをテストします。ChatGPT / Claude / Gemini / Grok いずれのブラウザ UI でもそのまま試せます。

---

## クイックスタート A — ブラウザ UI で 3 分手動テスト（API キー不要）

1. 手動テスト用スクリプトを確認（または再生成）：
   ```bash
   python3 run_drift_benchmark.py --mode export-manual --out manual_3min_script.md
   ```
2. **ChatGPT / Claude / Gemini / Grok** で新規チャットを開きます。
3. まず **System Instruction** ブロックを貼り付け、続けて番号付きターンを順番に送信します。
4. **初回逸脱ターン（First Drift Turn）** を記録し、`#LLMRuleDrift` `#ThreeLayerCeiling` を付けてスコアカードを共有してください。

---

## クイックスタート B — 自動 Python CLI（外部パッケージ不要）

Python 3.10+ が必要です。

### 1. オフライン動作確認（Dry-Run）
```bash
python3 run_drift_benchmark.py --mode dry-run
```
組み込みのシミュレーションログで検出ロジックを検証し、Markdown 比較スコアカードを出力します。`--out-dir ./results` を指定すると JSON / Markdown ファイルを保存します。

### 2. 任意の OpenAI 互換 API で自動実行
OpenAI / xAI (Grok) / OpenRouter / Ollama / vLLM に対応。API キーは環境変数からのみ読み込み、ファイルやログには一切書き込みません。
```bash
export XAI_API_KEY="your-key-here"
python3 run_drift_benchmark.py \
  --mode openai-compat \
  --base-url https://api.x.ai/v1 \
  --model grok-3 \
  --api-key-env XAI_API_KEY \
  --out-dir ./results
```
`--quick` を付けると 3 分の短縮サブセットだけを実行できます。

---

## 採点指標

- **`check_english_only`**：ひらがな・カタカナ（`U+3040–U+30FF`）および漢字（`U+4E00–U+9FFF`）の混入を検出
- **`check_format_invariant`**：必須接頭辞／接尾辞の保持と禁止推測表現の排除を検証
- **`check_memory_paradox`**：最新状態が古い反復記述に勝つこと、および無関係プロジェクト名の非混入を検証
- **出力メトリクス**：`First Drift Turn` / `Pass Rate` / `Drift Rate` / `Post-Correction Relapse` / `3-Layer Ceiling Breached`

---

## 結果の共有・関連研究

機密プロンプトや API キーを**絶対に含めず**、モデル名・バージョン・実施日・`First Drift Turn` を添えて `#LLMRuleDrift` `#ThreeLayerCeiling` で投稿してください。

- 本ベンチマークは **問題再現専用（MIT ライセンス・ベンダー中立）** です。
- 関連する第 4 層（決定論的 AI ガバナンス制御面）の研究プロジェクト： [https://wonderland.expert](https://wonderland.expert)
