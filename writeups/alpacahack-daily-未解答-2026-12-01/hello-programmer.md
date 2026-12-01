# hello-programmer

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | hello-programmer |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 15:57 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/hello-programmer.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web |
| 問題URL | https://alpacahack.com/daily/challenges/hello-programmer |
| METIS run | `9b478a534fe742c2935f3bc8e0b881e8` |

## 概要

反射型 XSS があるが CSP が nonce 方式の問題。nonce は base64(str(secrets.token_bytes)) で、関数を呼ばずに関数オブジェクトの表現を使っているため、プロセス内で一定。

## 解法

GET / を 2 回送って CSP の nonce が変わらないことを確かめ、その nonce を付けた <script> を ?username= に入れた。location= による移動は CSP に縛られないので、外部受信先（webhook.site、マスター指定）へ cookie を送らせた。

## 学び・再利用できる手法

- **nonce が関数の呼び忘れで固定になっていないか確かめる**（web）: nonce の生成で token_bytes などを呼ばずに関数オブジェクトを文字列化すると、値はプロセスごとに一定になる。応答の CSP ヘッダから読み取り、同じ nonce の script を注入できる。
  - 適用条件: CSP が nonce 方式で、複数回の応答で nonce が変わらない

## METISの記録

- 期間: 2026-12-01 15:15 JST 〜 2026-12-01 15:57 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 15:57 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 395,095 | `23ba4fb3fcb9fb1f6d6766982382ebb01b39bc2853503d1cae792ba2cf7f8c80` |
| 01-00-hello-programmer.tar.gz | 23,785 | `c9a9e6aecbd14a87abad58797f46ec573938e5351c6dfc3286f93f59c365a16c` |
| .metis-remote/6b9cf0926fc343afa81c7d5abc9b5d53.recv | 1,274 | `6bae5ff2ea6258a7701d18b6ac597650d12bef84ae99a899a8c70b5fe7615153` |
| .metis-remote/9ba4af198d064d019d3bb69bb2d85925.recv | 1,274 | `08bec58977b011e5696bc29cd534e9058b2a4adc39e8540a0e2b5bcaa7acd499` |
| .metis-remote/5fb8d774b63347179fa1203eff47f967.recv | 279 | `e95de2485dbd3f9011c699a0fa8fd45133c2b20c89c10cb2ebb4525eba425090` |

### 接続先

- 34.170.146.252:63238
- 34.170.146.252:15041

<sub>METIS writeup — 更新: 2026-12-01 16:03 JST</sub>
