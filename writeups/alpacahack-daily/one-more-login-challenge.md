# One More Login Challenge

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | one-more-login-challenge |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:16 JST） |
| Flag | `⟦answer:alpacahack-daily/one-more-login-challenge.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, mongodb, nosql-injection, blind |
| 問題URL | https://alpacahack.com/daily/challenges/one-more-login-challenge |
| METIS run | `7906cda7e5b144b998126964f718cd28` |

## 概要

Express の POST / が req.body の username と password をそのまま MongoDB の findOne に渡す。express.json() で JSON ボディを受け付けるため、password に {"$ne": ""} を送ると演算子として解釈され、admin でログインできてフラグが返る。

## 解析

index.js は urlencoded({extended:false}) と express.json() の両方を有効にしている。extended:false のフォーム形式ではネストしたオブジェクトを作れないため password[$ne]=x は文字列のまま照合され失敗する。一方 JSON ボディでは値にオブジェクトを渡せ、findOne({username, password}) の password に {"$ne":""} が入ると「空文字でない任意のパスワード」に一致する。admin のパスワードは randomBytes(32) で推測不能。

## 解法

1. GET / でログインフォームを確認（フォーム形式の password[$ne] は extended:false のため失敗）
2. 配布ソースで express.json() が有効なことを確認
3. 次を送信:
```
POST / HTTP/1.1
Content-Type: application/json

{"username":"admin","password":{"$ne":""}}
```
4. レスポンス本文がフラグ

## 使用したスクリプト

- [one-more-login-challenge-solver.py](files/one-more-log/one-more-login-challenge-solver.py)

## 学び・再利用できる手法

- フォーム形式で演算子注入が効かなくても、JSON パーサが有効なら JSON ボディで型を変えられる
- body-parser の extended:false は qs のネスト展開を無効にする

- **MongoDB operator injection via JSON body**（web）: 文字列を想定するフィールドに {"$ne":..} / {"$regex":..} を渡し認証回避・値の blind 抽出を行う。
  - 適用条件: 入力が型検証なしでクエリに渡り、JSON ボディが解釈される。

## METISの記録

- 期間: 2026-11-23 20:15 JST 〜 2026-11-23 20:16 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×4, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:16 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 393,156 | `c842218d5002ced504748200afbeed2df20f3a298798df175717f396e05fc5d8` |
| 01-00-one-more-login-challenge.tar.gz | 10,198 | `649d3e95097bf68386ada32892aa21723ab6462a1e0343fb7a6d642480e91a21` |
| .metis-derived/03bc221363824bb289199e9804a284cc.bin | 51,200 | `9bfcefef60dd0e48fb138745b3dbb12b0c8e21f8399be209754728706c143668` |
| .metis-web/3d4e890340dd43de9d36ce4d9bf43063.bin | 36 | `52d1fd485c2cc4a20f37e3603b08cb1ce304ad7e2fb7b1891e777b2378e15a48` |

<sub>METIS writeup — 更新: 2026-11-23 20:16 JST</sub>
