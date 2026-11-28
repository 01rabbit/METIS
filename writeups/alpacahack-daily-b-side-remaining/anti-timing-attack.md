# Anti Timing Attack

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily B-SIDE remaining |
| 問題番号 | anti-timing-attack |
| カテゴリ | Misc |
| 配点 | 1 |
| 状態 | 引き継ぎ待ち |
| Flag | - |
| タグ | tcp, fin-rst, side-channel, fixed-time |
| 問題URL | https://alpacahack.com/daily-bside/challenges/anti-timing-attack |
| METIS run | `1852db9a88854d94a358d8130b27e1b0` |

## 概要

固定応答時間の比較処理から、未読受信データによる TCP RST と通常 FIN の差を使って flag の接頭辞を復元する問題。実サーバー起動と公式提出はブラウザ基盤不調のため引継ぎ。

## 解析

サーバーは入力行を得ると flag を1バイトずつ比較し、不一致で比較を止める一方、接続を閉じる時刻は開始から0.5秒後に固定する。候補を既知接頭辞+次の1文字+LFとして送る。不正文字ならLFが未読で残り、Linuxのsocket closeはRSTとして見える。正しい文字なら次の期待文字とLFを比較するところまで進んで入力を全消費し、通常FINになる。完全一致ではcorrect!が返る。

## 解法

サインイン済み画面でSpawn Challenge Serverを実行し、表示されたhostとportへ `python3 .metis-state/work/anti-timing-attack/solve.py HOST PORT` を実行する。ソルバーは既知のAlpaca{から始め、backlog 16を越えない12接続単位で候補文字を並列試行する。唯一graceful closeになった文字を採用し、correct!受信時の候補をブラウザのflagフォームへ1回提出する。sandbox_test.pyで配布chall.pyを隔離環境内だけで起動し、任意のダミーフラグを11.534秒で完全復元、exit 0を確認した。

## 使用したスクリプト

- [solve.py](files/anti-timing-/solve.py)
- [sandbox_test.py](files/anti-timing-/sandbox_test.py)

## 学び・再利用できる手法

一定時間待ってから応答する対策でも、アプリケーションが受信データをどこまで消費したかによってTCP終了方法が変わると、FIN/RSTという別の観測量が比較進捗を漏らす。接続並列数はlisten backlog未満に抑える。


## METISの記録

- 期間: 2026-11-29 07:50 JST 〜 2026-11-29 07:53 JST
- 使用アクション数: 7（read_only_artifact_analysis ×4, sandboxed_dynamic_execution ×3）

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-11-29 07:53 JST | supported | TCP close semantics leak correct-prefix progress despite fixed response time | Static source: mismatch leaves trailing LF unread; sandbox test recovered a dummy flag via RST versus graceful FIN in 11.534 seconds |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 370,973 | `6e58d41b897f12c6296f105029d11f65afc353413515ab2d52ed8192e8699539` |
| 01-00-anti-timing-attack.tar.gz | 1,045 | `bc9c3d8700f1ae3ea10d2314f72061d858f7232beb80561876b88dde1b0ea028` |

<sub>METIS writeup — 更新: 2026-11-29 07:54 JST</sub>
