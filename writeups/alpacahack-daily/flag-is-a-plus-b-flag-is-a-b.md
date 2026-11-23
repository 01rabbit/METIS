# Flag is A+B

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | flag-is-a-plus-b |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 23:57 JST） |
| Flag | `⟦answer:alpacahack-daily/flag-is-a-plus-b-flag-is-a-b.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto, bitwise, math |
| 問題URL | https://alpacahack.com/daily/challenges/flag-is-a-plus-b |
| METIS run | `c6eccd33b18449bc98ad33adbd06fd2b` |

## 概要

A+B=FLAG で A|B と A^B のみが与えられる。恒等式 A+B=(A^B)+2(A&B) と A|B=(A^B)+(A&B) から FLAG=2(A|B)-(A^B) を計算するだけ。

## 解析

A と B は未知でもランダムでも関係ない。和は OR と XOR だけで決まる (A+B=(A|B)+(A&B), A&B=(A|B)-(A^B))。

## 解法

flag_int = 2*(A|B) - (A^B); long_to_bytes(flag_int) で文字列に戻す。

## 学び・再利用できる手法

- 加算は xor と and(carry) に分解できる
- 未知のランダム値でも和は不変量として復元できる

- **和を OR/XOR から復元する恒等式**（crypto）: A+B=(A|B)+(A&B) と A&B=(A|B)-(A^B) より A+B=2(A|B)-(A^B)。
  - 適用条件: A|B と A^B が既知で A+B が目的値であること。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-23 23:57 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 23:57 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 383,961 | `f27b1e7a1f42e0c6b7fc6f857bbd2e3a9a6a43f991a02c3439a3605355483a9f` |
| 01-00-flag-is-a-plus-b.tar.gz | 479 | `77ff844dc86e16d8284385d6f2ea204c3e61e59d65f80ba1ed8478fa9a8c5cf4` |
| .metis-derived/b0b8db15460849c692e4e7c60d24a9f2.bin | 10,240 | `7e35fe4e6f53cb1311c3b2c052f694d3349e303dc82a2eddb33f15e32f4aff0d` |

<sub>METIS writeup — 更新: 2026-11-23 23:57 JST</sub>
