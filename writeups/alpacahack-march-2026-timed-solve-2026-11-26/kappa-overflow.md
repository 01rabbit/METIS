# kappa-overflow

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | kappa-overflow |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:27 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/kappa-overflow.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pwn, windows, wine, seh, buffer-overflow |
| 問題URL | https://alpacahack.com/daily/challenges/kappa-overflow |
| METIS run | `1f83ec251b014bd79ecb8df3c2f8632a` |

## 概要

wine 上で動く Windows の pwn。gets で buf[64] を溢れさせて直後の target ポインタを壊すと、*target=1 でアクセス違反が起き、SetUnhandledExceptionFilter で登録された handler が win() を呼んで flag を出す。'A' を100バイト送るだけで解けた。

## 解析

配布物は chall.c、chall.exe（PE32+ x86-64）、Dockerfile。Dockerfile は ubuntu 22.04 と wine64 で、socat が 1337/tcp に wine64 ./chall.exe を公開し、stderr も接続に流す。main のローカル構造体 struct { char buf[64]; volatile int *target; } cache; に gets(cache.buf) を呼ぶので、65バイト目以降が target を上書きし、直後の *cache.target = 1; が不正アドレスへの書き込みになる。main の冒頭で SetUnhandledExceptionFilter(handler) を設定しており、handler は例外コードを表示した後に win() を呼んで flag.txt を出力する。例外はリターンアドレスや /GS クッキーより手前で起きるため、リークや ROP は要らない。

## 解法

'A' を100バイトと改行を kappa.in に書いた。問題ページの Spawn Challenge Server でインスタンスを起動し、metis remote grant で接続先を run に許可した。入力は metis remote pipe 経由で sendfile.py に渡し、ファイルの中身をそのまま送って応答を読んだ。target が 0x4141414141414141 の非正準アドレスになってアクセス違反 0xc0000005 が起き、handler 経由で flag が表示された。手元に wine 環境がないためローカルでの検証はしていないが、ソースから挙動が一意に決まるのでそのまま本番に送った。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [kappa-overflow-solve.py](files/kappa-overfl/kappa-overflow-solve.py)
- [kappa.in](files/kappa-overfl/kappa.in)
- [sendfile.py](files/kappa-overfl/sendfile.py)

## 学び・再利用できる手法

Windows の UnhandledExceptionFilter が win を呼ぶ構成では、制御フローを奪う必要はなく例外を起こせば足りる。ポインタの上書き直後にそのポインタへの書き込みがあれば、それが最短の例外源になる。

- **ポインタを壊して例外を起こし、例外ハンドラ側の win に入る**（pwn）: バッファの直後にあるポインタを無効なアドレスで上書きし、その後の書き込みでアクセス違反を起こす。登録済みの例外ハンドラが目的の処理を呼ぶなら、それだけで到達できる。
  - 適用条件: Windows（wine 含む）で SetUnhandledExceptionFilter や SEH のハンドラが win 相当を呼び、境界なしの入力でハンドラ到達前のポインタを壊せる場合。

## 参考

- https://alpacahack.com/daily/challenges/kappa-overflow

## METISの記録

- 期間: 2026-11-26 17:06 JST 〜 2026-11-26 17:27 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:27 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 393,934 | `1c0880693871c9c6d10e13374cd18525970fd9fb33ec7bade0b781471a8d5b12` |
| 01-00-kappa-overflow.tar.gz | 155,076 | `3e79c0eb6683c640febec1701c21a617c4ef92efb6292969219f73c9649ba616` |
| .metis-remote/3a2b3dc218e046cd8f8281d971af49bf.recv | 74 | `c3473ad85529382d0ecd0433e39b2efa02c9472a95189515265e376683265ff4` |

### 接続先

- 34.170.146.252:48606

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
