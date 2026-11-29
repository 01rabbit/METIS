# Re:Small d

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | re-small-d |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/re-small-d.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rsa, boneh-durfee, coppersmith |
| 問題URL | https://alpacahack.com/daily-bside/challenges/re-small-d |
| METIS run | `e99272444bbf412faa9090faaa02abf0` |

## 概要

秘密指数 d が n^0.269 程度と小さい RSA。Wiener の範囲は超えるが Boneh-Durfee の 0.292 未満なので、格子で d を求められる。

## 解法

ed = 1 + k(n+1+y)（y = -(p+q)）の小さい根を、mod e の 2 変数多項式として Coppersmith 法（m=5, t=2）で求めた。m=3, t=1 では見つからなかった。

## 使用したスクリプト

- [bd.sage](files/re-small-d/bd.sage)

## 学び・再利用できる手法

- **Boneh-Durfee で d < n^0.292 の RSA を破る**（crypto）: ed = 1 + k(n+1-(p+q)) を mod e の 2 変数多項式とみなし、小さい根 (k, -(p+q)) を格子で求める。パラメータ m, t を上げると上限に近づく。
  - 適用条件: d が n^0.25 より大きく n^0.292 より小さい（Wiener 攻撃では解けない）

## 参考

- https://alpacahack.com/daily-bside/challenges/re-small-d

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
| 00-problem.html | 364,360 | `98e87c6d0031e38909cbcff606c444fdde89106ea8b8a768d30d1f1aefecf703` |
| 01-00-re-small-d.tar.gz | 992 | `3103debc2b05b5e8cee9d9d8201e76e45c39d7c54c1958dc9ef550a9cd6495db` |

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
