# super_simultaneous_equations

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | super-simultaneous-equations |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:05 JST） |
| Flag | `⟦answer:alpacahack-daily/super-simultaneous-equations-super_simultaneous_equations.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto, polynomial, hensel, zmod-2^64 |
| 問題URL | https://alpacahack.com/daily/challenges/super-simultaneous-equations |
| METIS run | `3263cc61d8574b9e86275e9e6b93ce8c` |

## 概要

Z/2^64 上の5変数2次連立方程式(9式+x0固定)を、ビット単位のHensel的リフトで解く。解は一意に絞られ、x0..x4を8バイトずつ連結するとflagになる。

## 解析

式数(9)が未知数(4)より多く、mod 2^k の解を k を1ずつ増やして持ち上げると候補数が爆発せず1個に収束する。Groebner基底は不要。

## 解法

x0は線形式から確定。mod 2 の全16通りから開始し、各ビットkで x_i += t_i<<k (t in {0,1}^4) を試し、全式が mod 2^(k+1) で0になるものだけ残す。64ビットまで繰り返すと解が1つ残る。x0..x4を8バイトbig endianで連結しflagを得る。

## 使用したスクリプト

- [super-simultaneous-equations-solver.py](files/super-simult/super-simultaneous-equations-solver.py)

## 学び・再利用できる手法

- mod 2^n の多項式系は低ビットから逐次リフトする
- 過剰決定系なら分岐が増えず線形時間で解ける

- **mod 2^n 多項式系のビット単位リフト**（crypto）: mod 2 の解から始めて1ビットずつ上位へ拡張し、全式を満たす候補だけ保持するDFS/BFS。
  - 適用条件: 式数が未知数より多く、候補が爆発しない過剰決定系

## METISの記録

- 期間: 2026-11-23 19:56 JST 〜 2026-11-23 20:05 JST
- 使用アクション数: 1（official_flag_submission_browser ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:05 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 384,194 | `dba9be4fe74a1bab7a995308ec1ceb7db55e58a625e627da3bfa7dc1b189a5e0` |
| 01-00-chall.sage | 5,652 | `be020c771bd9cbf1a5d67e649f4f49b1c5283dbbe1e4ec3df5afef5bad742d93` |

<sub>METIS writeup — 更新: 2026-11-23 20:05 JST</sub>
