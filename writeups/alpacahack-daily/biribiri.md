# biribiri

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | biribiri |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:44 JST） |
| Flag | `⟦answer:alpacahack-daily/biribiri.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | bcrypt, truncation, signature-forgery, hash |
| 問題URL | https://alpacahack.com/daily/challenges/biribiri |
| METIS run | `9a26ee772d3c44e5b95827dc3032ca3b` |

## 概要

bcrypt(SECRET+ticket) を署名に使うが、bcrypt は入力を72バイトで切り詰めるため、先頭56バイト以降のticketを自由に改変できる。admin:true を後ろに付けて署名を流用する。

## 解析

SECRET(16B)+ticket のうち bcrypt が見るのは先頭72B、つまりticket先頭56B(prefix+memoのA32個)のみ。以降は署名に影響しない。bcrypt==4.3.0 は超過時に黙って切り詰める(5.x は ValueError)。

## 解法

提示されたticketの先頭56バイトを保持し、続けて '","admin":true}' を付けた有効なJSONをhexで送る。例: new = t[:56] + b'","admin":true}'。checkpw は同じ72Bを見て通り、json.loads(new)['admin'] is True を満たす。

## 使用したスクリプト

- [biribiri-solver.py](files/biribiri/biribiri-solver.py)

## 学び・再利用できる手法

- bcrypt は72バイト超を無視する。MACとして長い入力に使ってはいけない
- ライブラリのバージョン差(切り詰め vs 例外)に注意

- **bcrypt 72-byte truncation signature forgery**（crypto）: bcrypt を署名/MACとして秘密+メッセージに使うと72B以降が無視されるため、先頭72B以降を改変して署名を再利用できる。
  - 適用条件: 秘密長が既知で、メッセージ先頭 (72-秘密長) バイトを保てば残りを改変可能な構造。bcrypt 4.x など切り詰める実装。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:44 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:44 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 385,772 | `6d9b747fc762759da5c3d467e4e5858d658195bb3aaba2dff7c6ef12c3028c20` |
| 01-00-biribiri.tar.gz | 924 | `3cae6f3a7a831e450409064c39261288dd2fd8b98f36f167daed8717574a09bb` |
| .metis-derived/03eb6a228ce44b17ab6caf0f239dc749.bin | 10,240 | `984b28b0f73c27a476d1e72bc73b5f27a6eb6a9262d625a09452d96ae1966710` |
| .metis-remote/bb34947ab8554fe09101c46476bc3d3b.recv | 352 | `5426d1672deb5966a53221b9d9b32e65dc43a7dab4dd46730425ceaddcb39219` |
| .metis-remote/95d9238e777148a3809b4bc5d59be503.recv | 352 | `97a963432a857627ab90fd3dbd0efdafa758571326baaa45c16643e74d3ffbdb` |

### 接続先

- 34.170.146.252:60233

<sub>METIS writeup — 更新: 2026-11-24 00:44 JST</sub>
