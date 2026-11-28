# Magic Engine

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | magic-engine |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 00:57 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/magic-engine.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | nginx, virtual-host |
| 問題URL | https://alpacahack.com/daily/challenges/magic-engine |
| METIS run | `212b3d6c15ee4c9e87d51928a425ef53` |

## 概要

nginx の server_name で admin.alpaca.secret のときだけ secret.html を返す。Host ヘッダを変えるとフラグのページが出る。

## 解法

metis web request は Host の上書きを拒むため、metis remote exchange で生の HTTP（Host: admin.alpaca.secret）を送った。

## 学び・再利用できる手法

- **名前ベースの仮想ホストに Host ヘッダを偽って接続する**（web）: server_name で振り分ける設定では、Host を合わせるだけで別のサイトの中身が返る。
  - 適用条件: nginx 設定に既定以外の server_name がある

## 参考

- https://alpacahack.com/daily/challenges/magic-engine

## METISの記録

- 期間: 2026-11-29 00:43 JST 〜 2026-11-29 00:57 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_exchange ×1, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 00:57 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,814 | `57eb01738957e3ab8ee339d6eaff4ec4df1e3c10fb44dd012477d3dcddf40705` |
| 01-00-magic-engine.tar.gz | 2,288 | `ff6b69015ace6fd4d0adfbf14116e0f942d13b288b56beeae6b9813fa303d7d7` |
| .metis-remote/ef158fc342b349e88d083ae96850a8c9.recv | 471 | `c4b57a4d60bc66139ae313e80d9825f0d881d6061fd499182af41b1547bc5100` |
| .metis-remote/afda8d54817b470e88424568deafea63.json | 1,126 | `0a73aab270f6a94923c74ef988a5f2d31547f41a7794d15a8864f2875a7b9a88` |

### 接続先

- 34.170.146.252:48358

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
