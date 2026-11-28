# hit-and-hit

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | hit-and-hit |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | ブロック中 |
| Flag | - |
| タグ | timing-oracle, redos, parked |
| 問題URL | https://alpacahack.com/daily/challenges/hit-and-hit |
| METIS run | `a72a1c18d205493d963ae53b0fd7099a` |

## 概要

正規表現の照合時間を測るタイミングオラクル（ReDoS）の問題。本番の通信の揺らぎで判定が安定せず、保留にした。

## 解析

app.py は re.match(pattern, FLAG) の結果にかかわらず Hit!!! を表示する。差は照合時間だけに出る。

## 解法

未解決。先読みと入れ子の量指定子で、次の文字が文字クラスに含まれるときだけ照合を遅くした。手元では 3 つのダミーのフラグを復元できたが、本番では往復約 0.18 秒の揺らぎで 3 回とも結果が食い違った。量指定子を急に重くすると 30 秒の無通信タイムアウトで切断された。

## 学び・再利用できる手法

時間差のしきい値は往復時間の揺らぎより十分大きく取り、重さは数倍ずつ上げる。判定は多数決で確定させる。

- **正規表現の照合時間をオラクルにする（ReDoS）**（misc）: 先読みで条件を付け、満たすときだけ入れ子の量指定子で照合を指数的に遅くすると、1 文字ずつ情報が漏れる。
  - 適用条件: 正規表現を送れて結果は返らないが、応答時間が観測できる

## 参考

- https://alpacahack.com/daily/challenges/hit-and-hit

## METISの記録

- 期間: 2026-11-29 00:46 JST 〜 2026-11-29 01:35 JST
- 使用アクション数: 15（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×5, sandboxed_dynamic_execution ×8）

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:31 JST | incorrect | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 392,081 | `ce85a4c2db4275b5a617a530af213833040d93a9b8acf0ea0c7112b0247af004` |
| 01-00-hit-and-hit.tar.gz | 599 | `898b593ea4fc7f5f99cdec387839780cf456016fbce93877707ffe607790bca9` |
| .metis-remote/5291160011074750b19a1c03e4644386.recv | 3,213 | `a3749f6edc5f31a4c798db7610922f5a5c1546d4c63cddc873b1422e1f292f81` |
| .metis-remote/3fdb3b0f863f4d9a8282a6e6e2e1e2d6.recv | 581 | `0908339e236abade3a67eba559d7ef75804d64fe065a56db4c165f5371064ee2` |
| .metis-remote/ff0de284cf224d0bb9497a30d71ed74f.recv | 133 | `03b8a759c77b29673aa419c650fbb8222d2218c85a44094bb824a5a8c2719247` |
| .metis-remote/3ef68aa936da4c6284762579a032bd6b.recv | 2,611 | `37a7eaa604c1515432f49232ecc2c54ab039304b9483ec99b739bf7e0c906a39` |
| .metis-remote/453f1f27d6764622be82fe7ee6de925e.recv | 2,695 | `c18c01848873b3a9f8c43f6d1d7aedbe10b3e0056de614e80ef98ccf84c7ac29` |

### 接続先

- 34.170.146.252:63829

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
