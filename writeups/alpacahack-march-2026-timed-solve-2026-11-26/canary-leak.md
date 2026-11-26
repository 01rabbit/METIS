# canary-leak

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | canary-leak |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:34 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/canary-leak.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pwn, stack-canary, leak |
| 問題URL | https://alpacahack.com/daily/challenges/canary-leak |
| METIS run | `0f7e4acc61744efd84118ea7ddf0701f` |

## 概要

vuln() は buf から関数自身の stack canary まで書けて、直後に puts(buf) が走る。canary の最下位 NUL を上書きして残り7バイトを漏らし、それを Canary? に答えると flag が表示される。

## 解析

vuln() の buf は rbp-0xd0 にあり、canary = buf + 0xc8 は rbp-0x8、つまり関数自身の stack canary を指す。関数の冒頭でその値を buf より下の canary_saved（rbp-0xe0）に退避している。read(0, buf, 0xcf) は canary まで届き、その直後に puts(buf) が走る。続く read(0, &input, 8) の値が canary_saved と一致すれば flag.txt が表示される。表示は return 時の __stack_chk_fail より前なので、canary を壊しても構わない。

## 解法

buf を 0xc9 バイトの埋め草で満たして canary の最下位バイト（常に 0x00）を潰すと、puts が canary の上位7バイトまで出力する。出力の 0xc9 バイト目以降の7バイトを取り、先頭に \x00 を足した8バイトを Canary? への答えとして送る。ワーカーは metis sandbox でダミーの flag.txt を使い local_test.py でこの流れを確かめていた。本番では canary_pipe.py を metis remote pipe で動かした。canary の途中に 0x0a や 0x00 があると漏洩が途切れるので、その場合はやり直す作りにしてあるが、今回は1回で flag が出た（直後に stack smashing で落ちるが出力には影響しない）。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [solve_remote.py](files/canary-leak/solve_remote.py)
- [local_test.py](files/canary-leak/local_test.py)
- [canary_pipe.py](files/canary-leak/canary_pipe.py)

## 学び・再利用できる手法

puts の直前に配列から canary まで書けるなら、最下位の NUL だけを潰せば上位7バイトが読める。比較相手が書込み前に退避されていれば、canary を壊しても比較には影響しない。

- **canary の最下位 NUL を潰して文字列出力で漏洩させる**（pwn）: stack canary の最下位バイトは常に 0x00 なので、そこまで埋め草で上書きすると puts などの文字列出力が残り7バイトを出す。読んだ値の先頭に 0x00 を足せば元の canary になる。
  - 適用条件: バッファから canary まで書けて、その直後にバッファを文字列として出力する処理がある場合。canary 内に改行や NUL があると途切れるので再接続して引き直す。

## 参考

- https://alpacahack.com/daily/challenges/canary-leak

## METISの記録

- 期間: 2026-11-26 17:02 JST 〜 2026-11-26 17:34 JST
- 使用アクション数: 8（official_flag_submission_browser ×1, read_only_artifact_analysis ×5, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:34 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 393,733 | `9513c4b470857a067bfc5fa236d300b433750b4aa0171304594c27ec20f8babe` |
| 01-00-canary-leak.tar.gz | 3,781 | `cff3440b2997da386528699aabb80b2def0d1bad399638d27eb05827166dc8f4` |
| .metis-derived/97fc3c53903341438a769ded2897268f.bin | 30,720 | `9de0a4341a2e157b9e1dd6072eb61c0ec87aa5dbbe49a4a6b9105446fa7bc214` |
| .metis-derived/a6fc083759f44ad0bd289110879b80cb.bin | 16,296 | `edcfab8ec1d35bbd2d43657b27aa363c42ef97004f98fd1f175a059ee73db9ba` |
| .metis-derived/2c31a4ca26ab4d26913cb03658d607fb.bin | 27 | `710e93fed60f964664a7e9d631faa3d80b6a933047b0b3d9c0053795a175ac44` |
| .metis-remote/08323163f45f414eba2a4b46efec512b.recv | 278 | `236efeef65a93e73a1c29d49c7311fa79f386acd6d39ec74b22ddd36e9923e7e` |

### 接続先

- 34.170.146.252:61098

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
