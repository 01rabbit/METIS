# wither

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | wither |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:26 JST） |
| Flag | `⟦answer:alpacahack-daily/wither.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | bitwise, oracle, and |
| 問題URL | https://alpacahack.com/daily/challenges/wither |
| METIS run | `804c591b03494b06bf60a6301e2aa5d7` |

## 概要

各回 flag と乱数 key の AND を返すサーバ。複数回取得して OR を取れば flag が復元できる。

## 解析

cipher = flag & key で key は毎回独立一様。flag のビットが 1 なら出力ビットは確率 1/2 で 1、0 なら常に 0。よって N 回の出力の OR は誤り確率 2^-N で flag に一致する。

## 解法

サーバに 60-80 回 Enter を送り、Encrypted flag の hex を全て bytewise OR する。 acc = bytes(a|b for a,b in zip(acc,c))

## 使用したスクリプト

- [wither-solver.py](files/wither/wither-solver.py)

## 学び・再利用できる手法

- AND/OR 系の片側誤差は繰り返しサンプリングで集約できる
- 非決定的な暗号化オラクルは複数回問い合わせる

- **Repeated AND-mask sampling then OR**（crypto）: ランダムマスクとの AND 出力を多数回集めて OR すると平文が復元できる。
  - 適用条件: マスクが毎回独立で、同一平文を何度も暗号化できる

## METISの記録

- 期間: 2026-11-23 19:56 JST 〜 2026-11-23 20:26 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:26 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,638 | `1c28ca84f50dc4089f5c82f3c571b68d9f6d3eb6a5af497db6f9cf60b1b7d2c1` |
| 01-00-server.py | 527 | `eac78420a58e6b614cb349fde206b8ea4e81a02abd72d814133eb309d3d0cb73` |
| .metis-remote/d0176dd31ca2470c92e1ec39026ec203.recv | 14,200 | `8e9ec0f483d7d4e1c41612ccde6fbe662e1dfd44f49397f534e00400238e5266` |

### 接続先

- 34.170.146.252:63844

<sub>METIS writeup — 更新: 2026-11-23 20:26 JST</sub>
