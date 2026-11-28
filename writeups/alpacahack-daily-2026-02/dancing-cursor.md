# Dancing Cursor

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | dancing-cursor |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 00:53 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/dancing-cursor.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | ansi-escape, decoy |
| 問題URL | https://alpacahack.com/daily/challenges/dancing-cursor |
| METIS run | `381ca61e1d154e54b0b72a30ccc9515d` |

## 概要

シェルスクリプトが端末のカーソル移動エスケープでフラグを描き、最後におとりで上書きして消す。

## 解法

base64 を復号した出力を端末モデル（CUU/CUD/CUF/CUB/CR）で再生し、上書き前の 1 行目を読んだ。

## 学び・再利用できる手法

- **カーソル移動エスケープで描かれた文字を端末エミュレーションで復元する**（misc）: 書き込み位置を記録しながら再生すると、画面上の最終状態ではなく上書き前の文字も取り出せる。
  - 適用条件: 出力に ESC [ A/B/C/D などが多く、表示と実際の文字順が違う

## 参考

- https://alpacahack.com/daily/challenges/dancing-cursor

## METISの記録

- 期間: 2026-11-29 00:43 JST 〜 2026-11-29 00:53 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, read_only_artifact_analysis ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 00:53 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,425 | `e5e8b75ae0841577cab71916802fea2b862e022e523e62814f302d5833ef0a07` |
| 01-00-print-flag.sh | 1,302 | `f68c4e7769286e1352e651c3c613e4f9e80b045396888872e3f5fb5e1d0cb3c2` |

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
