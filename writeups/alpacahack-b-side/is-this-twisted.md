# Is this Twisted?

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | is-this-twisted |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/is-this-twisted.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | mt19937, distinguisher |
| 問題URL | https://alpacahack.com/daily-bside/challenges/is-this-twisted |
| METIS run | `6d6fa227b98747e6b07069636926a384` |

## 概要

提示される 624 個の値の並びが MT19937 の連続出力か、ただの乱数かを 300 回当てる。

## 解法

624 個を untemper して twist 後の状態 y とみなすと、本物なら y[623] と y[396] の関係から y[0] の下位 31 ビットが再現できる。一致すれば 1、しなければ 0 と答えた（偶然一致する確率は 2^-31）。

## 使用したスクリプト

- [solve.py](files/is-this-twis/solve.py)

## 学び・再利用できる手法

metis remote pipe の solver は stdout がサーバーへの送信になる。答えは stderr に出す。

- **twist の整合性で MT19937 の出力列を見分ける**（crypto）: MT19937 の連続出力は状態語の間に twist の線形関係を持つ。untemper した値でその関係を 1 本確かめれば、真の乱数列とほぼ確実に区別できる。
  - 適用条件: 624 個以上の 32 ビット値の並びが MT19937 由来かどうかを判定させる

## 参考

- https://alpacahack.com/daily-bside/challenges/is-this-twisted

## METISの記録

- 期間: 2026-11-29 08:35 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 369,465 | `4bd64f2790c5b75c68b7bc1ed5c0a6bdd53241f77e282c2acbc83a08e522046d` |
| 01-00-server.py | 437 | `1412a237715132fcf6ad29c89f69af93ba1d8fe5e688939a9958dfc25c0b221d` |
| .metis-remote/6a63fff2478a4e778003534e2dbd8b78.recv | 939,760 | `cad885b5e0141bb70db74c05b66b58158553d83fb04509a8539fa100294f7fec` |

### 接続先

- 34.170.146.252:22363

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
