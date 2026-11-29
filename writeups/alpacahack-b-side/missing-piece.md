# missing ✌️

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | missing-piece |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/missing-piece.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | shamir, finite-difference, gcd |
| 問題URL | https://alpacahack.com/daily-bside/challenges/missing-piece |
| METIS run | `ee41eacd5e9e4fbfb832d9f2c57ffa75` |

## 概要

法 P が伏せられた 2 次多項式の秘密分散。シェアの 3 階差分が P の倍数になることから P を求め、ラグランジュ補間で秘密を戻す。

## 解法

連続するシェア y について y[i+3]-3y[i+2]+3y[i+1]-y[i] を 7 個計算し、gcd を取ると 512 ビットの素数 P になった。シェア 1〜3 から f(0) を補間するとフラグになった。

## 使用したスクリプト

- [solve.py](files/missing-piec/solve.py)

## 学び・再利用できる手法

- **多項式の有限差分の gcd で伏せられた法を復元する**（crypto）: 次数 d の多項式の値の d+1 階差分は 0 になる。法が伏せられていれば差分は法の倍数なので、複数の差分の gcd で法が求まる。
  - 適用条件: 等間隔の x で多項式の値が mod P で与えられ、P が公開されていない

## 参考

- https://alpacahack.com/daily-bside/challenges/missing-piece

## METISの記録

- 期間: 2026-11-29 08:31 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 365,944 | `b42c0c556f0e235e1d4bda35166f736b94018d3b04a865876b6d412f9e915670` |
| 01-00-missing-piece.tar.gz | 1,535 | `ec98058dfd3c868da2ff5a2954f468f42ee6329d8a95962e56370b5a11cc28b7` |

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
