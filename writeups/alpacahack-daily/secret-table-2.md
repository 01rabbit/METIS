# secret-table-2

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | secret-table-2 |
| カテゴリ | web |
| 配点 | 4 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:59 JST） |
| Flag | `⟦answer:alpacahack-daily/secret-table-2.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, sqli, blind-sqli, sqlite, boolean-oracle |
| 問題URL | https://alpacahack.com/daily/challenges/secret-table-2 |
| METIS run | `064f58181d8241a5b6dd68d50d22e89a` |

## 概要

SQLite を使うログイン処理の username が f-string で SQL に埋め込まれており、ログイン成否の応答差を boolean oracle とした blind SQL injection。sqlite_master からランダム名の secret テーブルを特定し、そのテーブルの唯一の行を1文字ずつ二分探索で抽出した。

## 解析

/login は f-string でクエリを組み立てるため username が注入可能。行が返れば "Hello, admin!"、返らなければ "invalid credentials" となり、真偽判定オラクルになる。flag は secret_<hash> という名前の未知テーブルに1列1行で格納されている。

## 解法

username=admin' AND (COND) -- を oracle とし、length と unicode(substr(...)) の二分探索で文字列を抽出する。テーブル名は sqlite_master から LIKE 'secret\_%' で取得。列名が不明でも (select * from <table>) を1列のスカラサブクエリとして扱える。ソルバーをプロキシ経由で直接実行して取得した。

```python
def oracle(cond):
    u = "admin' AND (" + cond + ") -- "
    ...
    return r.startswith("Hello")
tbl = extract("select name from sqlite_master where type='table' and name like 'secret\\_%' escape '\\'")
print(extract(f"select * from {tbl}"))
```

## 使用したスクリプト

- [secret-table-2-solver.py](files/secret-table/secret-table-2-solver.py)

## 学び・再利用できる手法

- SQLite ではテーブル名を sqlite_master から引ける。
- 1列テーブルなら select * をスカラサブクエリにでき、列名推測が不要。
- 二分探索で1文字あたり約7リクエストに抑えられる。

- **ログイン成否を oracle とした SQLite boolean blind SQLi**（web）: 注入可能な認証クエリに AND (条件) を付加し、成功/失敗の応答差で真偽を得る。length と unicode(substr()) の二分探索で任意のサブクエリ結果を抽出する。
  - 適用条件: 文字列連結で組んだ SQL に注入でき、クエリ結果の有無が応答の違いとして観測できること。DB が SQLite。
- **sqlite_master による未知テーブル名の特定と select * スカラサブクエリ**（web）: テーブル名がランダム化されていても sqlite_master を LIKE で検索して名前を得る。1列テーブルなら (select * from t) をスカラ値として扱い列名を知らずに値を読める。
  - 適用条件: SQLite で任意サブクエリが評価でき、対象テーブルが単一列で構成されていること。

## METISの記録

- 期間: 2026-11-23 09:19 JST 〜 2026-11-23 09:59 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×5）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:59 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,942 | `7961851e19856dd3c3a1a4814518931c7c8348547dc4446994d5b6c66cc1acb3` |
| 01-00-secret-table-2.tar.gz | 1,859 | `4420a1801b05b1fae8367c8b37eeac4b1dc039ff6fbf8d6e76f545ed648e5b35` |
| .metis-derived/22e7a5f650e24c56ad15112d78bcb54f.bin | 10,240 | `006ddbee05fbe6154a1793014c755cd29f1aac108e82506d28b4a4c59f3967f6` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
