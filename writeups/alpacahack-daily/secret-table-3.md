# secret-table-3

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | secret-table-3 |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:44 JST） |
| Flag | `⟦answer:alpacahack-daily/secret-table-3.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | sqli, sqlite, blind |
| 問題URL | https://alpacahack.com/daily/challenges/secret-table-3 |
| METIS run | `36537543f9354b8a8c0466670a53f149` |

## 概要

ログインフォームの username/password が文字列連結で SQL に入る SQLite の SQLi。応答が Hello か invalid credentials かの差を oracle にし、secret テーブルの flag を boolean blind で抽出する。

## 解析

/login は f-string で SELECT を組み立てる。UNION の結果は表示されず、返るのは Hello / invalid credentials / SQL error のみ。flag は別テーブル secret にあるため、真偽差による blind 抽出が必要。

## 解法

username=admin' AND ((SELECT unicode(substr(flag,i,1)) FROM secret LIMIT 1)>m) -- を送り、応答が Hello かで二分探索。先に length(flag) を求めて全文字を復元する。stdlib urllib のみのスクリプトで実装（ローカル sqlite で検証済み）。

## 使用したスクリプト

- [secret-table-3-solver.py](files/secret-table/secret-table-3-solver.py)

## 学び・再利用できる手法

- 結果が表示されない SQLi は応答差で boolean blind にする
- unicode(substr()) の二分探索で1文字約21リクエスト

- **ログイン成否を oracle とした SQLite boolean blind SQLi**（web）: AND (条件) -- を付加し、length と unicode(substr()) の二分探索で別テーブルの値を抽出する。
  - 適用条件: 文字列連結の SQL に注入でき、結果の有無が応答差として観測できること。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:44 JST
- 使用アクション数: 10（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, scoped_web_requests ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:44 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,356 | `b35b831a6ce36618efe11b893776a5e269d17a6231ebaa3bdc7ba3164c83d63f` |
| 01-00-secret-table-3.tar.gz | 1,775 | `d768b25e4a17516aa8ab77f2020bfc82d5dc3ed4f1ad88eff6c468de415e2a66` |
| .metis-derived/7d0669fd845b4e739fad3fcc66ed1093.bin | 10,240 | `6f76b4037833b56249e6cfe9d3e5542d43a8446c4561f804108580a94de26621` |
| .metis-web/aeb0dde3b3ca499585827faeb688e5a9.bin | 12 | `aab054edd91d7082ba9aee15bf5a35da770446ea5d0916a9768b3d45f7792adc` |
| .metis-web/980a8037f27148f9b98086d8d4c16a4c.bin | 12 | `aab054edd91d7082ba9aee15bf5a35da770446ea5d0916a9768b3d45f7792adc` |
| .metis-web/b0fd26ed303f4923b1f03ea4a77f6cad.bin | 19 | `8310ebc38b283d74e5a71c280909bc2dc89c41188e57dc104aa17f59ccd7c8fe` |

<sub>METIS writeup — 更新: 2026-11-24 00:44 JST</sub>
