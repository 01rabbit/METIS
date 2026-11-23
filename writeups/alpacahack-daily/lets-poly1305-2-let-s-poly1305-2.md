# Let's Poly1305! 2

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | lets-poly1305-2 |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:44 JST） |
| Flag | `⟦answer:alpacahack-daily/lets-poly1305-2-let-s-poly1305-2.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | poly1305, mac, clamp, forgery |
| 問題URL | https://alpacahack.com/daily/challenges/lets-poly1305-2 |
| METIS run | `a6f6b8122e024e53975ad3520df55d76` |

## 概要

Poly1305のsを既知として与えられ、任意メッセージ1回分のタグから r を復元し、admin=true のタグを偽造する問題。

## 解析

16バイトのメッセージ1ブロックなら acc = (m+2^128)*r mod p で、タグ = (acc + s) mod 2^128。sが既知なので acc mod 2^128 が分かり、acc < 2^130 なので上位2bitの候補は4通り。r*c^-1 mod p を計算し、clampされたrのビットパターン(各ワード上位4bit=0、特定バイト下位2bit=0)を満たすものがほぼ一意に残る。

## 解法

1) HINTのsを読む。2) 'A'*16 を送りタグtを得る。3) t' = (t - s) mod 2^128、k=0..3 で acc=t'+k*2^128、r=acc*inv(c) mod p をclamp条件で絞る。4) admin=true は1ブロックなので tag=((c'*r mod p)+s) mod 2^128 をlittle endianで出力。ローカルでPoly1305参照実装に対し300/300一致。

## 使用したスクリプト

- [lets-poly1305-2-solver.py](files/lets-poly130/lets-poly1305-2-solver.py)

## 学び・再利用できる手法

- MACの秘密の半分が既知でも、残りがclamp済み乗法鍵なら1回のタグで復元できる
- mod 2^128 の切り詰めは候補数が少ないので全探索し、構造(clamp)で絞る

- **Poly1305 single-block key recovery with known s**（crypto）: sが既知のとき、1ブロックのメッセージのタグからaccを復元し、r=acc/c mod pをclamp条件でフィルタして一意に決める。
  - 適用条件: sが既知、任意メッセージ1回のタグが得られ、r再利用で別メッセージのタグが要求される。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:44 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:44 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,447 | `34cf73b7c25d4b2df719e49c7db475327d5fd0f70af68c3825fcdfe01fa7eda0` |
| 01-00-server.py | 527 | `c449ae0c7e3d3985191208e251e856e4d95ede36fc305f14fdc492c885c91f21` |
| .metis-remote/3a49ac92f34b437d87b1d836e3304fba.recv | 112 | `4352739e60d1e35e6f3c2afd5ec5fa1c6f4a4905f02a33ced8665cf284648fc3` |

### 接続先

- 34.170.146.252:12987

<sub>METIS writeup — 更新: 2026-11-24 00:44 JST</sub>
