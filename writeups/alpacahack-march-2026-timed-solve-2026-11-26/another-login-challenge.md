# another-login-challenge

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | another-login-challenge |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:04 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/another-login-challenge.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, javascript, prototype, auth-bypass, express |
| 問題URL | https://alpacahack.com/daily/challenges/another-login-challenge |
| METIS run | `0f3904aac60848f4aeb24b317036d099` |

## 概要

Express login check `users[username].password !== password`. Sending username=constructor with no password field gives undefined !== undefined = false, which bypasses the check and returns the flag.

## 解析

index.js uses urlencoded({extended:false}) and checks `const user = users[username]; if (!user || user.password !== password) ...`. users is a plain object, so prototype properties resolve too. users['constructor'] is Object (truthy) and Object.password is undefined. If the request omits password, req.body.password is also undefined and the strict comparison passes. The browser form has required on password, so the POST must be sent directly.

## 解法

Spawn the instance, then send `POST / ` with Content-Type: application/x-www-form-urlencoded and body `username=constructor` (no password field). METIS: `metis web request RUN_ID http://INSTANCE/ --method POST --form username=constructor`. The response body is the flag. Officially verified as correct by submitting it in the browser.

## 学び・再利用できる手法

Looking up user input in an object (obj[key]) reaches prototype properties (constructor, __proto__, toString); use Object.hasOwn or a Map. An unsent field is undefined, so a strict comparison can still pass with undefined === undefined.


## METISの記録

- 期間: 2026-11-26 17:02 JST 〜 2026-11-26 17:04 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×7, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:04 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 397,972 | `1b8258f6e64a7495f2b555b99fdbdd4afd03fe773b9d9fe8ced8327d36069f35` |
| 01-00-another-login-challenge.tar.gz | 8,343 | `fce5cb5e9a5d7b3c452631547f13ed4f04aa36ea6a8405df6c477f2480da6021` |
| .metis-derived/138c3d2f406444518c08f953f0d974a1.bin | 40,960 | `03d3b3ea000e85a428df274c10380c9b7aaaccdd14f0077e7015fc2eb070d74b` |
| .metis-web/db3699dbf9a7462fbd05e358096e683e.bin | 42 | `2a8cd46f01a34cf81e9a4256852e59dc2fa8542e4535b9713f393825935ed89b` |

<sub>METIS writeup — 更新: 2026-11-26 17:05 JST</sub>
