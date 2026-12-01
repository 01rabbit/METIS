# paca-paca-authenticator

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | paca-paca-authenticator |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 15:37 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/paca-paca-authenticator.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto |
| 問題URL | https://alpacahack.com/daily/challenges/paca-paca-authenticator |
| METIS run | `aaac69b536a240b7a01df23579353b30` |

## 概要

AES-CBC で暗号化したトークンの IV を利用者に入力させ、復号した JSON の name が llama なら flag を出す問題。デバッグ出力で元の IV が分かる。

## 解法

最初の平文ブロックが既知（{"name": "alpaca）なので、IV' = IV ⊕ P1 ⊕ Q として 1 ブロック目だけを {"name":  "llama に書き換えた。残りのブロックとパディングはそのまま有効。

## 使用したスクリプト

- [solve.py](files/paca-paca-au/solve.py)

## 学び・再利用できる手法

- **CBC の IV を指定できれば 1 ブロック目を自由に書き換えられる**（crypto）: CBC の 1 ブロック目は IV との XOR で決まる。既知の平文 P1 を Q にしたいなら IV' = IV ⊕ P1 ⊕ Q を渡す。後続ブロックとパディングは変わらない。
  - 適用条件: 復号時の IV を利用者が指定でき、1 ブロック目の平文が分かっている

## METISの記録

- 期間: 2026-12-01 15:15 JST 〜 2026-12-01 15:37 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 15:37 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 391,199 | `adb8d3cdb21b2542d41a7698b551545c8c34aaf9a1278c86934bd12a142af9e4` |
| 01-00-server.py | 1,161 | `d6878274b499ff853891aa40db923d37835ace430f8ad8160710d787f0a75b3a` |
| .metis-remote/ac6899c65e234f078ff4454fe77181b0.recv | 340 | `e8ff017cfb90b9d7ee55683a87b4e5cd025c001dabe587cb33f78f5d8d5c8952` |

### 接続先

- 34.170.146.252:58567

<sub>METIS writeup — 更新: 2026-12-01 15:48 JST</sub>
