# Let's PolyPoly!

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | lets-polypoly |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/lets-polypoly-let-s-polypoly.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | poly1305, nonce-reuse, mac-forgery |
| 問題URL | https://alpacahack.com/daily-bside/challenges/lets-polypoly |
| METIS run | `d5848e0d993743feac09ca5ad80505c4` |

## 概要

同じ鍵と nonce で Poly1305 のタグを 2 回もらえる。2 つのタグの差から r を求め、admin=true のタグを偽造する。

## 解法

1 バイトの 'a' と 'b' のタグの差は (c1-c2)·r mod p に 2^128 の繰り上がりが付いたもの。繰り上がり j = -5..5 を試し、Poly1305 の clamp（22 ビットが 0）を満たす r を採用した。s を逆算して admin=true のタグを計算した。

## 使用したスクリプト

- [solve.py](files/lets-polypol/solve.py)

## 学び・再利用できる手法

metis remote pipe の solver は stdout がサーバーへの送信になる。答えは stderr に出す。

- **nonce を使い回した Poly1305 で r を求めてタグを偽造する**（crypto）: 鍵と nonce が同じなら s は共通なので、2 つのタグの差は r の 1 次式になる。clamp の固定ビットで繰り上がりの候補を絞れる。
  - 適用条件: 同じ鍵と nonce で、選んだメッセージのタグを 2 回以上得られる

## 参考

- https://alpacahack.com/daily-bside/challenges/lets-polypoly

## METISの記録

- 期間: 2026-11-29 08:35 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 371,315 | `aef2bb0746ed4d9ade517104339cc17c48b43aa17bc0ab6175556b871cce79a8` |
| 01-00-server.py | 537 | `fd978f3b39234fdc844fac000258d53d23f8bce4ef66e215cffd284695e396b4` |
| .metis-remote/eec0064d07464654bedf0fa14a2687a0.recv | 106 | `d26a024a1920e02eb787460e5e444075f100952d316f90b2b0c477d7d2604bdc` |

### 接続先

- 34.170.146.252:16430

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
