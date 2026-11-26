# flag-printer-2026

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | flag-printer-2026 |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:36 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/flag-printer-2026.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, socat, timeout, network |
| 問題URL | https://alpacahack.com/daily/challenges/flag-printer-2026 |
| METIS run | `9f67341ce88c494f9d701a9a977b715f` |

## 概要

flag を1文字ずつ i 秒待ちながら出力するが、socat -T5 の無通信タイムアウトで波括弧の直後に切断される。クライアントから1秒ごとに改行を送って socat のタイマーを延命し、12文字の flag 全体を受け取った。

## 解析

server.py は12文字の flag を1文字ずつ出し、i 文字目の後に time.sleep(i) する。Dockerfile は socat -T5 tcp-listen:1337,fork,reuseaddr exec:'python server.py' で、-T5 はどちらの方向にも5秒間データが流れなければ接続を閉じる。'{' は index 6 なので、その後の sleep(6) が5秒を超え、そこで切れる。以降の待ちは7〜10秒になる。

## 解法

クライアントからおよそ1秒ごとに改行を1バイト送れば、client→server 方向にデータが流れて socat の無通信タイマーがリセットされる。python は stdin を読まないが、送る数十バイトはパイプのバッファに収まる。インスタンスを起動して接続先を許可し、fp_pipe.py を metis remote pipe で動かして約70秒まで改行を送り続けた。待ち時間の合計は 0+1+…+10 の55秒ほどで、その間に flag 全体が届いた。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [solve.py](files/flag-printer/solve.py)
- [fp_pipe.py](files/flag-printer/fp_pipe.py)

## 学び・再利用できる手法

socat の -T は双方向の無通信タイマーなので、受信が止まっていても送信側からデータを流せば延命できる。

- **socat -T の無通信タイムアウトを送信で延命する**（misc）: socat -T N はどちらの方向にも N 秒データが流れないと切断する。サーバーが長く黙る区間でも、クライアントから定期的に1バイト送ればタイマーがリセットされる。
  - 適用条件: 出力の途中に長い待ちがあり、socat の -T で切られている場合。サーバー側が入力を読まなくても、送る量がパイプのバッファに収まれば問題ない。

## 参考

- https://alpacahack.com/daily/challenges/flag-printer-2026

## METISの記録

- 期間: 2026-11-26 17:06 JST 〜 2026-11-26 17:36 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×2, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:36 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 395,128 | `f3fceab5a4ee8adb943d8f3a40de8931e4a36d1e49aa143d813f8c30fc6d433f` |
| 01-00-flag-printer-2026.tar.gz | 530 | `94b6af0c8dc410aae7c54e5f05675076a789cb99af2b05bddec4896d6d888bee` |
| .metis-remote/5b301c09c0454c378beb63cbd4e843df.recv | 12 | `39253da6cf280e256ca5c9b2a46f4dbb0ce580210bf7c19766a0a9e8f407ff59` |

### 接続先

- 34.170.146.252:21345

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
