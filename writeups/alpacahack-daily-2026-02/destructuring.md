# destructuring

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | destructuring |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:11 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/destructuring.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | javascript |
| 問題URL | https://alpacahack.com/daily/challenges/destructuring |
| METIS run | `c1c85b556e61489d90de6baf51892b7f` |

## 概要

JavaScript の分割代入パターン 5 段に合う JSON を作り、束縛された変数が 0,1,2,... と並ぶようにする。

## 解法

各段の const パターンを解析して、穴と入れ子を埋めた JSON を生成し、プロンプトごとに 1 行ずつ送った。

## 学び・再利用できる手法

- **分割代入パターンから束縛値を指定どおりにする JSON を逆生成する**（misc）: パターンの構造（配列の穴、オブジェクトのキー、入れ子）をたどって値を配置すれば、束縛を自由に決められる。
  - 適用条件: 入力 JSON を分割代入し、束縛変数の値を検査している

## 参考

- https://alpacahack.com/daily/challenges/destructuring

## METISの記録

- 期間: 2026-11-29 00:43 JST 〜 2026-11-29 01:11 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:11 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,856 | `6a9a039562f6f56fbfb4f9d790e5993cafe84273227733aaa5537a9812a84bef` |
| 01-00-destructuring.tar.gz | 3,334 | `1e8691ff18c1a47ee6748cc4aea81c52303fad0815abdebb4c524346840c12b4` |
| .metis-remote/505cb31e28874d59997c7d4cf9d62127.recv | 5,184 | `52d7ad3a4041a43db782e14d48eafcb6e1283031b81cdf719ee780dea5ea0b57` |

### 接続先

- 34.170.146.252:63609

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
