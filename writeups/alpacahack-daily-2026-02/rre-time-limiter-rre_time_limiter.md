# RRe_Time_Limiter

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | rre-time-limiter |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 00:52 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/rre-time-limiter-rre_time_limiter.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crt |
| 問題URL | https://alpacahack.com/daily/challenges/rre-time-limiter |
| METIS run | `6cd4042bfa7542c9b84e9510b40e75f1` |

## 概要

フラグを 2〜349 の 70 個の素数で割った余りが与えられる。中国剰余定理で復元できる。

## 解法

70 個の余りに CRT（Garner）を適用した。積は 467 ビットでフラグより大きいので一意に決まる。

## 学び・再利用できる手法

- **小さな素数の剰余を CRT で結合して秘密を復元する**（crypto）: 法の積が秘密より大きければ、余りの組から秘密が一意に決まる。
  - 適用条件: flag % p が多数の互いに素な p について与えられる

## 参考

- https://alpacahack.com/daily/challenges/rre-time-limiter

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
| 00-problem.html | 385,846 | `ba34a7514bcfd7a41adebde86d8f200f95e1c656fed81dab175984a33dc60be7` |
| 01-00-rre-time-limiter.tar.gz | 633 | `ab4e60b387ca0938accb9f3bcef4ad25ec2ad3df15a5425e2e29633eeb754485` |

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
