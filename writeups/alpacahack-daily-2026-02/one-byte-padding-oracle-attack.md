# One Byte Padding Oracle Attack

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | one-byte-padding-oracle-attack |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:21 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/one-byte-padding-oracle-attack.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | padding-oracle |
| 問題URL | https://alpacahack.com/daily/challenges/one-byte-padding-oracle-attack |
| METIS run | `56e3b99718e34d26bddcd09a78787f77` |

## 概要

各ブロックが ? を 15 個とフラグの 1 文字でできており、復号後のパディング検査の真偽が返る。各ブロックの最後の 1 バイトだけを特定すればよい。

## 解法

前のブロックの最後のバイトを書き換えて unpad が通る値を探し、g ^ 1 ^ prev[15] から文字を求めた。765 回の問い合わせで復元した。

## 学び・再利用できる手法

- **1 バイトだけのパディングオラクルで各ブロックの最終バイトを復元する**（crypto）: 直前の暗号文ブロックの最終バイトを総当たりし、パディングが 0x01 として通る値から平文の最終バイトが分かる。
  - 適用条件: CBC の復号でパディングの正否が分かり、各ブロックの未知部分が 1 バイト

## 参考

- https://alpacahack.com/daily/challenges/one-byte-padding-oracle-attack

## METISの記録

- 期間: 2026-11-29 00:43 JST 〜 2026-11-29 01:21 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:21 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 391,811 | `30277faaf54cb9d3ba8318ed0ab49bea201ba52e9a23180b0319186ad2cd1153` |
| 01-00-one-byte-padding-oracle-attack.tar.gz | 1,505 | `a60cf96fb713892d02778f741a448e663ac0f7c48a17e1908760c8cdbc93b6fe` |
| .metis-remote/6626879e6e62440897e821b164da2e5a.recv | 16,562 | `81d41ea17413171e82edfab2be2ce0d2f5bb7d231e0b07e9e6b44f4b0ad6b2b5` |

### 接続先

- 34.170.146.252:43492

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
