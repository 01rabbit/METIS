# SITE/2

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | site2 |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:14 JST） |
| Flag | `⟦answer:alpacahack-daily/site2-site-2.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | http2, h2c, curl |
| 問題URL | https://alpacahack.com/daily/challenges/site2 |
| METIS run | `b8cccb1210094d1bbe72e940f4150607` |

## 概要

Node の http2.createServer() は平文 HTTP/2 (h2c) のみを話すため、通常のブラウザや HTTP/1.1 では到達できない。prior knowledge の h2c で直接接続すればフラグが返る。

## 解析

server.js は TLS なしの http2.createServer() で、どのストリームにもフラグ入りの本文を返す。ブラウザは h2c を使わないので「アクセスできない」だけで、認証や分岐は無い。

## 解法

curl --http2-prior-knowledge http://HOST:PORT/ を実行する。あるいは raw TCP で PRI * HTTP/2.0 のプリフェイス、空 SETTINGS、HEADERS(0x82 0x86 0x84) を送り、DATA フレームを読む。

## 使用したスクリプト

- [site2-solver.py](files/site2/site2-solver.py)

## 学び・再利用できる手法

- - http2.createServer は平文 h2c: curl --http2-prior-knowledge を使う
- - ブラウザ非対応のプロトコルは raw ソケットでも話せる

- **平文 HTTP/2 (h2c) へ prior knowledge で接続**（web）: TLS なしの HTTP/2 サーバは Upgrade や ALPN が無く、curl --http2-prior-knowledge か手組みのフレームで接続する。
  - 適用条件: サーバが node:http2 の createServer など h2c のみで待ち受けている。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:14 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, read_only_artifact_analysis ×5, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:14 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,454 | `178831d9d1fbe5a02d388eda9fd20d5ace49a446f2292911385ad92a934afcf0` |
| 01-00-site2.tar.gz | 520 | `7d8e861a6dcb88433a43fd87b16e9a81f334695f0b02ae8ba26846a79f99e856` |
| .metis-derived/845d26872d5f4418af3ada6c4d3b56b2.bin | 10,240 | `88ce0cf6cec1854f73e86e09794d69a340de8b6463c9093fb48c5678c7590001` |
| .metis-remote/0c39b075df194adfbf4706d74dd4ac1f.recv | 132 | `c0954ec673548d7e007cde9c3b3efe04e09451754687ff7c09adf99bc9bdc836` |

### 接続先

- 34.170.146.252:19267

<sub>METIS writeup — 更新: 2026-11-24 12:14 JST</sub>
