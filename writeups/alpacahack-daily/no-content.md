# No Content

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | no-content |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:09 JST） |
| Flag | `⟦answer:alpacahack-daily/no-content.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | http, raw-socket, 204 |
| 問題URL | https://alpacahack.com/daily/challenges/no-content |
| METIS run | `e285fe024e934c9aae4398238821464c` |

## 概要

204 No Content と Content-Length: 0 を返した後にフラグを wfile.write で書き込むサーバ。通常のHTTPクライアントはボディを読み捨てるため、生ソケットで読む。

## 解析

app.py は send_response(204) と Content-Length 0 の後に body を書き込む。ボディはTCPストリーム上に流れるが、HTTPクライアントは無視する。

## 解法

raw socket で GET / HTTP/1.1 (Connection: close) を送り、受信した全バイトを読むとヘッダ後にフラグが付いている。nc や socket で取得。

## 使用したスクリプト

- [no-content-solver.py](files/no-content/no-content-solver.py)

## 学び・再利用できる手法

- HTTPクライアントが隠すバイトは生ソケットで確認する
- Content-Length と実際の書き込みの不一致に注目

- **Raw socket でHTTP応答の余剰ボディを読む**（web）: ヘッダと実ボディ長が食い違う応答は生TCPで全バイトを読む。
  - 適用条件: サーバがContent-Length/204後に追加データを書く

## METISの記録

- 期間: 2026-11-23 19:56 JST 〜 2026-11-23 20:09 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, read_only_artifact_analysis ×5, remote_service_exchange ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:09 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,618 | `bc88f1599a90beda145f340a32ee2f49c279fe50b658c57ae15eba6c874eab5b` |
| 01-00-no-content.tar.gz | 753 | `47993f076ce58c12e58f008986de5d62c05077fc7cfe8ac704dcf7e223d77f98` |
| .metis-derived/6d77e025ca2548f9abdf3fdd5657b73d.bin | 10,240 | `38d14ae0732e4e8986b560252fcc0d9d798fe627abc841536fb7f2b30ba872fa` |
| .metis-remote/7f0c91a5063542db9f1914f4fcfaa62f.recv | 195 | `3d877c6292b21a6220275f5c1da731cbbc40c301deb562eafecb77da6cdd3f2d` |
| .metis-remote/a791a5bca5a34466b5fd337a53409304.json | 538 | `eb607841a63ac6102551e5516e290d0ca3953911776718cae3c790e3cefac223` |

### 接続先

- 34.170.146.252:29879

<sub>METIS writeup — 更新: 2026-11-23 20:09 JST</sub>
