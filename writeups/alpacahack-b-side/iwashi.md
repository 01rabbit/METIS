# iwashi

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | iwashi |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/iwashi.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | knapsack, lattice, lll |
| 問題URL | https://alpacahack.com/daily-bside/challenges/iwashi |
| METIS run | `c06edd5524454cb181106694fe3524b6` |

## 概要

100 個の実数の重みからなるナップサック暗号。10^180 倍して整数化すると低密度の部分和問題になり、格子基底縮約で解ける。

## 解法

重みと目標の和を整数にして CVP 埋め込みの格子を作り、LLL/BKZ（fpylll）で 0/1 解を得た。解から捕食された文字列を復元し、その sha256 を AES 鍵にして暗号文を復号した。

## 使用したスクリプト

- [solve2.py](files/iwashi/solve2.py)

## 学び・再利用できる手法

- **低密度ナップサックを格子基底縮約（LLL/BKZ）で解く**（crypto）: 重みが大きく要素数に対して密度が低い部分和問題は、CJLOSS 型の格子の最短ベクトルに 0/1 解が現れる。小数の重みは一定倍して整数化すればよい。
  - 適用条件: 部分和の目標値と重みが公開され、重みのビット長が要素数より十分大きい

## 参考

- https://alpacahack.com/daily-bside/challenges/iwashi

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
| 00-problem.html | 364,110 | `4f387f01feb0683422dcf2d4b138b52938e1e56139ac445ea793a779756deb26` |
| 01-00-iwashi.tar.gz | 10,977 | `ef485304a067bcd832290b1582f80d22629367100f1b2aeb692a9acce6b50726` |

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
