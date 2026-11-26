# vuln4vuln

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | vuln4vuln |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:30 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/vuln4vuln.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pwn, got-overwrite, readv, bss-overflow |
| 問題URL | https://alpacahack.com/daily/challenges/vuln4vuln |
| METIS run | `74b5635dd8054fdfaa8409d91b039535` |

## 概要

fgets が 0x27 バイト読むため、グローバル変数 passwd の後ろにある iov.iov_base を上書きできる。readv で strcmp@GOT を win に書き換えてシェルを取り、flag を読んだ。

## 解析

chal.c（no-PIE、Partial RELRO）のグローバル変数は name @ 0x404070（0x10）、passwd @ 0x404080（0x10）、iov @ 0x404090（iov_base 8バイトと iov_len 0x10）の順に並ぶ。fgets(name, 0x28, stdin) は 0x27 バイトまで読んで直後に NUL を書くので、passwd を越えて iov.iov_base の8バイトを書き換えられる（最上位バイトは NUL 終端で0になる）。続く readv(0, &iov, 1) はその番地へ 0x10 バイト書くため、任意番地への16バイト書き込みになる。書き込み先を strcmp@GOT（0x404028）にして win（0x4011f6）を入れると、直後の strcmp(passwd, PASSWD) が win() になり execve("/bin/sh", NULL, NULL) が走る。後ろの8バイトは readv@GOT に当たるが、以後 readv は呼ばれないので壊れても構わない。

## 解法

ペイロードは 'A'*32 と p64(0x404028) の下位7バイトで fgets ぶんの 0x27 バイト（改行なし）、続けて readv ぶんの p64(0x4011f6) + p64(0x401040) の16バイト、合わせて55バイトになる。stdin はバッファなし（setbuf(stdin, NULL)）なので、その後ろのバイトはそのまま /bin/sh に渡る。ワーカーは metis sandbox でシェル取得まで確かめていた。本番用の vuln4vuln.in には55バイトの後にフラグファイルを cat して exit するコマンドを付けた。問題ページの Spawn Challenge Server でインスタンスを起動し、metis remote grant で接続先を run に許可した。入力は metis remote pipe 経由で sendfile.py に渡し、ファイルの中身をそのまま送って応答を読んだ。シェルの出力として flag が返った。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [vuln4vuln.payload.bin](files/vuln4vuln/vuln4vuln.payload.bin)
- [vuln4vuln.in](files/vuln4vuln/vuln4vuln.in)
- [sendfile.py](files/vuln4vuln/sendfile.py)

## 学び・再利用できる手法

bss 上の小さな溢れでも、隣にポインタ（iovec）があれば任意番地書き込みになる。no-PIE と Partial RELRO なら GOT を書き換えて win に飛ばせる。

- **隣接する iovec の base を上書きして readv で GOT を書き換える**（pwn）: グローバルの iovec が溢れるバッファの直後にあれば、iov_base を任意番地に向けられる。その後の readv がそこへ書くので、GOT のエントリを win に差し替える。
  - 適用条件: no-PIE かつ Partial RELRO で、溢れの直後に iovec や書き込み先ポインタがあり、その後に readv などの書き込みと、書き換えた GOT 関数の呼び出しが続く場合。stdin がバッファなしなら残りの入力をそのままシェルに渡せる。

## 参考

- https://alpacahack.com/daily/challenges/vuln4vuln

## METISの記録

- 期間: 2026-11-26 17:07 JST 〜 2026-11-26 17:30 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, read_only_artifact_analysis ×4, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:30 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 392,922 | `57167a7101c0c21fa22db2d018f95ebb90765a612066b8e8c7a37b2a963af749` |
| 01-00-vuln4vuln.tar.gz | 3,893 | `2887f9e16ea934205753eef612a3b0d0e2a09c3fb96e74580d93bcdf071fc2cd` |
| .metis-derived/1cec8bff09ca4d2ca70196cdc07fb923.bin | 30,720 | `d244a122b181dc092b05c604f98e9f4e2cb38d2f0faf0e6e0eeee910ddb1bfbd` |
| .metis-derived/8f7581ce7676405cbfeeb1258eee43c9.bin | 16,400 | `86aefc94720b0671a3fb2d2210ac1db3d439e8af07eb8c2fd17dc6096615668d` |
| .metis-remote/a5d9cc0bbc6e40faa9c34294716e741c.recv | 89 | `0bdc8fa13daea96090620de52ab6b5d4a0b460e08b7486d3266cb011163244d9` |

### 接続先

- 34.170.146.252:40817

<sub>METIS writeup — 更新: 2026-11-26 18:07 JST</sub>
