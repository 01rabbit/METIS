# curl as a service 2

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | curl-as-a-service-2 |
| カテゴリ | web |
| 配点 | 5.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 10:02 JST） |
| Flag | `⟦answer:alpacahack-daily/curl-as-a-service-2.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, ssrf, curl, gopher, internal-service |
| 問題URL | https://alpacahack.com/daily/challenges/curl-as-a-service-2 |
| METIS run | `8d5354e2574c467a9faf6b7807a6c89a` |

## 概要

/curl がユーザ指定 URL を curl に渡す SSRF。内部の socat サービス secret:1337 は最初の1行が "Give me a flag" なら flag を返す。HTTP ではリクエスト行が先頭になるため使えず、gopher:// で任意の1行を送って flag を得た。

## 解析

frontend の /curl は curl --silent --show-error <url> の stdout/stderr を返す。プロトコル制限なし。secret サービスは socat 経由で Python の input() を実行し、strip() 後の1行目が "Give me a flag" と一致すれば flag.txt を出力する。gopher はセレクタ+CRLF のみを送るため、先頭行を完全に制御できる。

## 解法

単発リクエストで解ける。

```
POST /curl
url=gopher://secret:1337/_Give%20me%20a%20flag
```

gopher URL の先頭1文字 (_) はタイプ指定として捨てられ、残りが URL デコードされて送信される。JSON の output に flag が入る。

## 学び・再利用できる手法

- 生 TCP の行プロトコルを SSRF で叩くなら gopher:// が最も自由度が高い。
- gopher のパス先頭1文字はアイテムタイプとして消費されるのでダミーを置く。

- **curl SSRF で gopher:// を使い内部 TCP サービスへ任意データを送る**（web）: gopher://host:port/_<URLエンコードしたデータ> で、HTTP ヘッダなしに任意のバイト列（改行含む）を内部の生 TCP サービスへ送信し応答を受け取る。
  - 適用条件: curl 等の gopher 対応クライアントにユーザ指定 URL が渡る SSRF があり、到達先が行ベースなど HTTP 以外のテキストプロトコルであること。

## METISの記録

- 期間: 2026-11-23 09:20 JST 〜 2026-11-23 10:02 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×7, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 10:02 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 389,223 | `d5eb866cbf0dcbe719e40133ffb5b263e5666331338aed4cda1d41723d0c4010` |
| 01-00-curl-as-a-service-2.tar.gz | 1,938 | `f3d60349f090810bb6ade750a7c2bf601269497ccfa4ef60befe9dbfac9277b0` |
| .metis-derived/0dd494b82bc342069b6ff1051eb4bfe1.bin | 20,480 | `14cc8100707ca0874951025b89d822f74c08a812486524dd6c4b4d80ebc6571f` |
| .metis-web/c43952a6925e4945bc5af610dc4e3bd7.bin | 134 | `bc11d7c606c2f49fc457fd2ae217bae2929fab9e012c2019537763e20b4a35a4` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
