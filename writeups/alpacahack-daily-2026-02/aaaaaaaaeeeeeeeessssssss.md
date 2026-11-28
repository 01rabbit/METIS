# AAAAAAAAEEEEEEEESSSSSSSS

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | aaaaaaaaeeeeeeeessssssss |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:23 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/aaaaaaaaeeeeeeeessssssss.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | aes-ecb, chosen-plaintext |
| 問題URL | https://alpacahack.com/daily/challenges/aaaaaaaaeeeeeeeessssssss |
| METIS run | `1464185b7cca4c519d912bf596515ea8` |

## 概要

フラグの 2 文字ずつを各 8 回繰り返した 16 バイトのブロックを AES-ECB で暗号化している。全組み合わせを 1 回で暗号化させれば対応表が作れる。

## 解法

57 文字の文字種のすべての 2 文字の組（3249 ブロック）を 1 回の問い合わせで暗号化させ、フラグの暗号文のブロックを表で引いた。

## 学び・再利用できる手法

metis remote pipe の solver は stdout がサーバーへの送信になる。答えは stderr に出す。

- **ECB の選択平文で全候補の暗号文の表を作る**（crypto）: ECB は同じ平文ブロックが同じ暗号文になる。候補ブロックをすべて暗号化させれば、対象ブロックを表引きで復号できる。
  - 適用条件: 同じ鍵で任意の平文を暗号化でき、秘密が少ない候補のブロックに分かれる

## 参考

- https://alpacahack.com/daily/challenges/aaaaaaaaeeeeeeeessssssss

## METISの記録

- 期間: 2026-11-29 00:45 JST 〜 2026-11-29 01:23 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:23 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,426 | `78b8f68256bd0d0dd11f0e6e32947e82aa584d4f86954a6958b7af74be6035d2` |
| 01-00-server.py | 712 | `1809c795bef28a1321fc7b6e9773c94797822d88d46ac9f44faa669c72d552e8` |
| .metis-remote/0c74904f373f49b992aefdcf0ddaabe6.recv | 97,404 | `1df76591071bb99def66a305319eac25ae446cc28a66ff70602a29022ab8f704` |
| .metis-remote/905564b453f24e7598da804f66d54bbf.recv | 97,404 | `2463599b80c4c7927756d58b5a62197196769b9476954275e91713d3d1877be6` |

### 接続先

- 34.170.146.252:59718

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
