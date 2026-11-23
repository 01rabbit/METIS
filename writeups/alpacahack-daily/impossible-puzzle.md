# Impossible Puzzle

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | impossible-puzzle |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:05 JST） |
| Flag | `⟦answer:alpacahack-daily/impossible-puzzle.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | php, type-juggling, loose-comparison |
| 問題URL | https://alpacahack.com/daily/challenges/impossible-puzzle |
| METIS run | `93e2a3f7b4924f4281393cc47e7e5691` |

## 概要

PHPのstrlenが異なり、かつ == で等しい2文字列を送るとflagが得られる。数値文字列同士のloose comparisonを突く問題。

## 解析

PHPの == は両辺が数値文字列のとき数値として比較する。そのため '1e1' と '10' は文字列長が3と2で異なるが 10.0 == 10 で真になる。型チェックは is_string のみで、=== が使われていない。

## 解法

POST A=1e1, B=10 を送る。strlen(A)=3 != strlen(B)=2 かつ A == B が成立しflagが表示される。(A=0, B=0.0 などでも可)

## 使用したスクリプト

- [impossible-puzzle-solver.py](files/impossible-p/impossible-puzzle-solver.py)

## 学び・再利用できる手法

- PHPでは == を使った文字列比較は数値文字列で型ジャグリングが起きる
- 比較には === を使う

- **PHP numeric string loose comparison**（web）: 数値文字列同士の == は数値比較になるため、表記が異なる同値の文字列(1e1と10など)で等価判定を通せる。
  - 適用条件: サーバがPHPで == を用いて文字列を比較している

## METISの記録

- 期間: 2026-11-23 19:56 JST 〜 2026-11-23 20:05 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, read_only_artifact_analysis ×5, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:05 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,171 | `e28a51813a0b5be499f629f4248ddb56f7abc416244b4b71d7d381b5e70e1023` |
| 01-00-impossible-puzzle.tar.gz | 1,080 | `32c80101a308efb99daae646df7b94f0f3780485baf85bca8bd36f0af658ff5a` |
| .metis-derived/0b996a932eec4a6093e2ec513dc3a1e1.bin | 10,240 | `e091f2024677342ff77e5c8818028d9b58870ee755860ea3e4db5643f8525609` |
| .metis-web/4318314f326b461fa33bb5dd2c48de8a.bin | 938 | `9487d2683bb5e31ecd07e78d836baa2b13d78e5a7c0935aa08642baccf754ffe` |

<sub>METIS writeup — 更新: 2026-11-23 20:05 JST</sub>
