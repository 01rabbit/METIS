# Let's Poly1305!

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | lets-poly1305 |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:43 JST） |
| Flag | `⟦answer:alpacahack-daily/lets-poly1305-let-s-poly1305.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | Poly1305, MAC, forgery |
| 問題URL | https://alpacahack.com/daily/challenges/lets-poly1305 |
| METIS run | `afaad2c6fb19455ca2a6150b5cc284d0` |

## 概要

Poly1305 の r が既知で s のみ未知。任意メッセージの tag から s を逆算し、admin=true の tag を偽造する。

## 解析

tag = ((poly_acc(r,m) mod p) + s) mod 2^128 であり、r が既知なら poly_acc は自分で計算できる。1回のオラクル呼び出しで s が完全に復元できる (one-time MAC の鍵再利用ではなく、鍵の半分漏洩で破綻)。

## 解法

1) HINT の r を取得。2) 適当なメッセージ(例 'a')を送り tag を得る。3) s = tag - acc(r,m) mod 2^128。4) tag(admin=true) = acc(r,TARGET)+s mod 2^128 を little-endian hex で送る。acc は r をクランプし、16バイトブロック+0x01 を加算して r 倍、mod 2^130-5 を繰り返す。RFC8439 のテストベクタで実装を検証済み。

## 使用したスクリプト

- [lets-poly1305-solver.py](files/lets-poly130/lets-poly1305-solver.py)

## 学び・再利用できる手法

- Poly1305 は r か s のどちらかが既知なら 1 tag で残りが決まる
- 自前実装は RFC 8439 のベクタで検証する

- **Poly1305 の既知 r から s を復元して偽造**（crypto）: r が既知なら poly 評価値を自前計算し、観測した tag から s を引き算で求めて任意メッセージの tag を生成する。
  - 適用条件: r が漏洩し s が固定で、tag を1回取得できる。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:43 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:43 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,290 | `ecdca351be1700702fd92fc2220ed170d1723f89563e0c6601c20132532a9e70` |
| 01-00-server.py | 527 | `bb563b65f61ec48dd4bae69f96937c198bc7c2a91a974f8eced29c988af0ab80` |
| .metis-remote/49cf0b45f5e1430180f8612f06de8217.recv | 126 | `78838b3e9bcae2c7527b6794fe254d2841acc826be2398f35b57a52738ac79f3` |

### 接続先

- 34.170.146.252:32679

<sub>METIS writeup — 更新: 2026-11-24 00:44 JST</sub>
