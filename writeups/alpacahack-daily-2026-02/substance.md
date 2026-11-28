# Substance

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | substance |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 00:52 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/substance.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | gcd |
| 問題URL | https://alpacahack.com/daily/challenges/substance |
| METIS run | `efc7e5c6895e4b0baf279ae89cc26df4` |

## 概要

フラグ m に 2〜2026 の乱数 3 つを掛けた値が 2 回出力される。2 つの出力の最大公約数を取り、小さな約数で割るとフラグが戻る。

## 解析

chal.py は flag*r1*r2*r3 を 2 回表示する。gcd(out1, out2) は flag と共通の小さな因数の積になる。

## 解法

gcd を計算し、1〜10^7 の約数 d で割って ⟦answer:alpacahack-daily-2026-02/substance.md:solution#1⟧ で終わるものを探した。d=18 だけが該当した。

## 学び・再利用できる手法

- **同じ秘密に別の乱数を掛けた出力の gcd で秘密を取り出す**（crypto）: m*r と m*s が分かれば gcd は m に小さな因数が付いた値になる。残りの小さな因数は総当たりで外せる。
  - 適用条件: 同じ平文に小さな乱数を掛けた値が複数出力される

## 参考

- https://alpacahack.com/daily/challenges/substance

## METISの記録

- 期間: 2026-11-29 00:43 JST 〜 2026-11-29 00:52 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, read_only_artifact_analysis ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 00:52 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 385,508 | `087b952dc620aac8407590ea849d835101962c7ead6164a16b6d7eeb17e88b5f` |
| 01-00-substance.tar.gz | 422 | `17785b359654957ff5f7932386f995add4006c681e39906aff668120161053e2` |

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
