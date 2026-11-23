# login-bonus-3

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | login-bonus-3 |
| カテゴリ | pwn |
| 配点 | 6.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:48 JST） |
| Flag | `⟦answer:alpacahack-daily/login-bonus-3.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pwn, dangling-pointer, use-after-return, stack-reuse, strcmp-bypass |
| 問題URL | https://alpacahack.com/daily/challenges/login-bonus-3 |
| METIS run | `7d654a35659b4419a69861b313bfc5e7` |

## 概要

generate_password() がローカル配列 secret へのポインタを返す dangling pointer 問題。そのスタック領域は次に呼ばれる auth() の input[256] の offset 224 と重なるため、入力自体に「パスワード」を書き込める。先頭 16 バイトと offset 224 に同じ 16 バイト文字列を置いて strcmp を一致させ、system("/bin/sh") を得た。

## 解析

`*password = secret;` で関数ローカルの char secret[32] のアドレスを呼び出し元に返しており、generate_password の return 後はスタックが解放される。続く auth() の input[256] が同じスタック領域に配置され、secret は input+224 に当たる (sandbox 実験で k=224 を確認)。auth は 1 バイトずつ read し改行で止めるだけなので NUL を含むバイト列を送れる。strlen(input)==16 かつ strcmp(input, password)==0 なら成功。

## 解法

input = P(16B) + NUL + パディング (offset 224 まで) + P + NUL を送る。password は input+224 を指すので strcmp は一致する。
```python
P=b"A"*16
d=bytearray(b"\x01"*224); d[0:16]=P; d[16]=0
d+=P+b"\x00"
o.write(bytes(d)+b"\n")
```
sandbox で `[+] Success` とシェル実行を確認し、`metis remote pipe` で本番から flag を取得した。

## 使用したスクリプト

- [login-bonus-3-solver.py](files/login-bonus-/login-bonus-3-solver.py)

## 学び・再利用できる手法

- ローカル変数へのポインタを返す関数は、直後に呼ばれる関数のスタックフレームと重なる。重なりのオフセットは実際に動かして確かめるのが早い。
- read を 1 バイトずつ行う入力は NUL を含められるので、strlen と後半データを別々に制御できる。

- **スタックの dangling pointer を後続関数の入力バッファで上書きして比較を一致させる**（pwn）: 関数がローカル配列のアドレスを返すと、その領域は次に呼ばれる関数のローカル変数と重なる。後続関数の入力バッファが重なる場合、入力の一部が「比較対象の秘密値」になるため、入力先頭と重なり位置に同じ文字列を置けば比較を自由に成立させられる。重なりオフセットは disassembly のフレームサイズか、sandbox での総当たりで求める。
  - 適用条件: use-after-return になる dangling stack pointer があり、それが後続関数のユーザー入力バッファと重なる。入力が NUL を含められる (read ベース等)。

## METISの記録

- 期間: 2026-11-23 09:21 JST 〜 2026-11-23 09:48 JST
- 使用アクション数: 10（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:48 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,278 | `54c8095430d9fc5a8ef6db518f2771015a13655c6dcc43f7e694bc3f96b12465` |
| 01-00-login-bonus-3.tar.gz | 3,675 | `8d45da3cac3424ac0351842870e311240d3540fe250f3771f93a909e1c981095` |
| .metis-derived/7b2a150951c74680b952119f6cb52063.bin | 20,480 | `1c96465a8f67cd5d8e1e418d32e3385ed964bf42365d54ec6892f4c47d3533d8` |
| .metis-derived/189be24a02fb4534ab8322919ec4ed5b.bin | 16,648 | `659c24705ceb88afac105ea633c8ed40a6b524a3080199e1737734863533b675` |
| .metis-remote/3b591262a3e34d42817e7baf43eeb5dd.recv | 221 | `929c7e60d473251d10f49cef99444511efd8d681ed98d435e96ef7d3957945ee` |

### 接続先

- 34.170.146.252:54427

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
