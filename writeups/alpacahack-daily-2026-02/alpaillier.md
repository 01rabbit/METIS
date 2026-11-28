# Alpaillier

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | alpaillier |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 00:52 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/alpaillier.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | paillier, nonce-reuse |
| 問題URL | https://alpacahack.com/daily/challenges/alpaillier |
| METIS run | `620bc742cf5d4bb89e296a17250576a1` |

## 概要

Paillier 暗号でフラグを 1 バイトずつ暗号化しているが、乱数 r^n を全バイトで使い回している。

## 解析

c_i / c_0 = (1+n)^(b_i - b_0) mod n^2 = 1 + n(b_i - b_0) なので、バイトの差がそのまま読める。

## 解法

b_0 = 'A' として、k = (c_i * c_0^-1 mod n^2 - 1) / n を各バイトに足した。素因数分解は不要。

## 学び・再利用できる手法

- **乱数を使い回した Paillier 暗号文の比から平文の差を読む**（crypto）: g=n+1 のとき (1+n)^d = 1+nd mod n^2 となる。同じ r^n なら暗号文の比から平文の差が分かる。
  - 適用条件: Paillier で r（r^n）がループの外で一度だけ作られている

## 参考

- https://alpacahack.com/daily/challenges/alpaillier

## METISの記録

- 期間: 2026-11-29 00:45 JST 〜 2026-11-29 00:52 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, read_only_artifact_analysis ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 00:52 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 385,021 | `bdfc0dee9c0d6b33e9f256989ac24d7211a19b2a097afcbfa981bf1328bd99dc` |
| 01-00-alpaillier.tar.gz | 5,781 | `98a2c998c06b9869a70e43c5205c25cbb92285b35cc78e879a53f53cfa4ca92f` |

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
