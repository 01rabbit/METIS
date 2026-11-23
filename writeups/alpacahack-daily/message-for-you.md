# Message For You

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | message-for-you |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:08 JST） |
| Flag | `⟦answer:alpacahack-daily/message-for-you.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | flask, session, cookie, base64 |
| 問題URL | https://alpacahack.com/daily/challenges/message-for-you |
| METIS run | `59530c35c38c40ee84e0ffc722d4efda` |

## 概要

Flask の session cookie は署名のみで暗号化されないため、'/' にアクセスして得た cookie の payload を base64 デコード(必要なら zlib 展開)するだけでフラグが読める。

## 解析

app.py は session['message'] にフラグ入り文字列を格納する。Flask のクライアントサイド session は itsdangerous で署名されるだけで内容は平文(base64url JSON、長い場合は先頭 '.' で zlib 圧縮)。

## 解法

GET / で Set-Cookie: session=... を取得し、'.'区切りの先頭(先頭が'.'なら2番目)を base64url デコード、'.'始まりなら zlib.decompress、JSON から message を読む。

## 使用したスクリプト

- [message-for-you-solver.py](files/message-for-/message-for-you-solver.py)

## 学び・再利用できる手法

- Flask の session は署名のみで改竄不可だが秘匿ではない
- cookie が '.' で始まれば zlib 圧縮

- **Flask session cookie の平文デコード**（web）: 署名のみの Flask セッション cookie を base64url+zlib でデコードして機密値を読む
  - 適用条件: 秘密情報が session に格納されている

## METISの記録

- 期間: 2026-11-23 19:55 JST 〜 2026-11-23 20:08 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×4, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:08 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,871 | `c530d55efc8572dc4324db8029d48639cab790ad00e0b0d756468db197a20a54` |
| 01-00-message-for-you.tar.gz | 954 | `cf5f7054a8a2d397c94ca16902442bb22304067b95e90045076b118dfb0921ea` |
| .metis-derived/bdb8dd1481b24a7fa55d134c403511fd.bin | 10,240 | `083ae79d3a41ed89d2a5f80920a371e37743fc3b7806b334f4b32644078858e7` |
| .metis-web/2e5848f087064d5d993099f28ef56bf7.bin | 295 | `b14ca051bb096d4f3d4b9668595a9d190cda59ee172fd9f0dc67aa0159bf8d4d` |

<sub>METIS writeup — 更新: 2026-11-23 20:08 JST</sub>
