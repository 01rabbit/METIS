# CAuth

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | c-auth |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:12 JST） |
| Flag | `⟦answer:alpacahack-daily/c-auth-cauth.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | json, cJSON, null-byte, parser-differential |
| 問題URL | https://alpacahack.com/daily/challenges/c-auth |
| METIS run | `6011c6ae254b404792cefd282684789d` |

## 概要

Flask プロキシがフォームのキーに -custom を付けて JSON 化し、Rust バックエンドが cJSON で username を取得する。キーに NUL を入れると cJSON 側で文字列が切り詰められ username として解釈される。

## 解析

プロキシは key が 'username' のものだけ除外し、他は '<key>-custom' で JSON に入れた後、末尾に乱数の username を置く。cJSON は C 文字列でキーを扱うため、\u0000 以降が切り捨てられる。さらに get_object_item は先頭一致を返すため、先に出現する偽キーが優先される。

## 解法

POST / に application/x-www-form-urlencoded で 'username%00=Admin' を送る。JSON は {"username\u0000-custom":"Admin","username":"user-..."} となり、cJSON では先頭キーが 'username' 扱いで値 Admin が選ばれ、フラグが返る。curl --data 'username%00=Admin' http://HOST/

## 使用したスクリプト

- [c-auth-solver.py](files/c-auth/c-auth-solver.py)

## 学び・再利用できる手法

- C ライブラリ(cJSON)は NUL でキーが切れる。パーサ差異を疑う
- サフィックス付与型のキー検証は NUL で回避できる

- **NUL バイトによる C 文字列キー切り詰め**（web）: Python 側では有効な NUL 入りキーが C 製 JSON パーサでは切り詰められ、予約キーと衝突する。
  - 適用条件: C 実装の JSON パーサを使い、先頭一致でキー検索する

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:12 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×8）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:12 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,103 | `ae2c410e313d8c70a55d2def412dc45cd2b7c2298d46debfa1c7ffc77d32f263` |
| 01-00-c-auth.tar.gz | 6,774 | `6bae3d0e7366aaeda8fe6862c92d67558e6b6699e47d6e0b4a6e28fa0a75b2d3` |
| .metis-derived/277ddc53474a40e6a580302c1f7bfc87.bin | 30,720 | `3b4d39ed3ee84a1b9fcc834973355e1186a48f3847ead9887b053595c04f714d` |

<sub>METIS writeup — 更新: 2026-11-24 12:12 JST</sub>
