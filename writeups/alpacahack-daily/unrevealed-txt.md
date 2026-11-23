# Unrevealed TXT

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | unrevealed-txt |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:32 JST） |
| Flag | `⟦answer:alpacahack-daily/unrevealed-txt.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | DNS, AXFR, zone transfer, command argument injection, misc |
| 問題URL | https://alpacahack.com/daily/challenges/unrevealed-txt |
| METIS run | `b4c2c277c4914297afe75d776735e164` |

## 概要

dig をラップした TCP サービスで、ゾーンが任意クライアントからの AXFR を許可している DNS 設定を突いて、ランダム名の TXT レコードに置かれたフラグをゾーン転送で取得する問題。

## 解析

app/server.py は input() を shlex.split して dig @dns の引数に渡すため、任意の dig オプションとクエリ名を指定できる。dns 側の named.conf は allow-transfer { any; } で、recursion は無効。フラグの TXT レコード名は Dockerfile の sed により 32 文字のランダム文字列に置換されるため、名前を推測する必要はない。レコード名を当てずに、ゾーン全体を AXFR で列挙すれば TXT の値が見える。

## 解法

1. 接続直後に出る prompt "$ dig " を検出する。
2. 入力に "alpaca.internal AXFR" を送る。サーバ側は dig @dns alpaca.internal AXFR を実行する。
3. 応答全体から Alpaca{...} の形式を正規表現で抽出する。

核心部分:
  PAYLOAD = b"alpaca.internal AXFR\n"
  m = re.search(rb"Alpaca\{[^}\s]*\}", out)

ライブ接続での検証は未実施。ローカルでは想定形式の出力を流し込んで抽出を確認した。

## 使用したスクリプト

- [unrevealed-txt-solver.py](files/unrevealed-t/unrevealed-txt-solver.py)

## 学び・再利用できる手法

- ランダム名の隠し場所でも、ゾーンの転送許可が緩ければ AXFR で全レコードが読める
- 外部入力を dig などのコマンド引数にそのまま渡すと、オプションやクエリの注入につながる
- named.conf の allow-transfer は必要なサーバ以外に制限する

- **ゾーン転送 (AXFR) によるレコード列挙**（misc）: 権威 DNS の allow-transfer が any の場合、AXFR で全レコードを取得し、ランダム名の TXT も発見できる。
  - 適用条件: 対象ゾーンへの AXFR が任意クライアントに許可されており、TCP 53 に到達できる
- **shlex 分割された引数の dig への注入**（misc）: 入力を shlex.split して外部コマンドに渡す場合、クエリ名やオプションを差し込んでコマンドの挙動を変えられる。
  - 適用条件: 入力が shlex で分割され、コマンドの引数として連結されている

## METISの記録

- 期間: 2026-11-23 19:57 JST 〜 2026-11-23 20:32 JST
- 使用アクション数: 10（official_flag_submission_browser ×1, read_only_artifact_analysis ×8, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:32 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,820 | `cb29470eb66b0bae9c50b7a75ce854b889835e1852db83de05513ec837c6703b` |
| 01-00-unrevealed-txt.tar.gz | 1,201 | `3e77f7d6f0475102c6f94785cdbbe79a0a3fe25973b80dfb48cf59f6d761413e` |
| .metis-derived/bc22503e1ca6445d840bba18c78c5083.bin | 10,240 | `1e0c46e91213acd4606015ba1efc56b361c687dfc72aac2e2a27f280b2bde87a` |
| .metis-remote/51a832f5adfd4210bb87f3dade2aa7e6.recv | 790 | `2a1f56d996510bfa4ef9a6531be533aa4e926b2752c9682bcd121ede161d28c9` |

### 接続先

- 34.170.146.252:28020

<sub>METIS writeup — 更新: 2026-11-23 20:32 JST</sub>
