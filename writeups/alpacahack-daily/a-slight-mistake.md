# A slight mistake

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | a-slight-mistake |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:44 JST） |
| Flag | `⟦answer:alpacahack-daily/a-slight-mistake.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pwn, stack, rbp-overwrite, stack-pivot, leave-ret |
| 問題URL | https://alpacahack.com/daily/challenges/a-slight-mistake |
| METIS run | `775162e690d54d2faff9e305911f0f20` |

## 概要

read(0,name,66) で64バイトバッファに対し2バイトだけ溢れ、greet の保存済み rbp の下位2バイトを書き換えられる。leak された main の alpaca アドレスから name の位置を計算し、偽 rbp を name に向けて leave; ret を乗っ取り win() へ飛ぶ(stack pivot)。

## 解析

canary 無し・no-PIE。66バイト read は saved rbp の下位2バイトのみ上書き可能で、return address には届かない。しかし greet の leave で rsp=rbp(偽)となり、続く ret が偽 rbp+8 から戻り先を読む。main が alpaca のスタックアドレスを教えてくれるため name のアドレス(alpaca-0x50)が確定し、上位バイトは元の rbp と同じなので下位2バイトだけで十分。

## 解法

leak の alpaca を a とする。payload = b'A'*8 + p64(win) + b'B'*48 + p16((a-0x50)&0xffff)。greet の leave で rsp=name, pop rbp(AAAAAAAA), ret で win に到達し execve('/bin/sh') が起動。その後 cat flag.txt。ローカル(qemu)で uid=nobody のシェル取得を確認。

## 使用したスクリプト

- [a-slight-mistake-solver.py](files/a-slight-mis/a-slight-mistake-solver.py)

## 学び・再利用できる手法

- off-by-few の saved rbp 上書きでも leave;ret で stack pivot できる
- スタックアドレス leak があれば下位バイトのみの上書きで偽フレームを自バッファに向けられる

- **Saved rbp partial overwrite for leave;ret stack pivot**（pwn）: リターンアドレスに届かない数バイトの溢れでも、保存 rbp の下位バイトを書き換え、関数エピローグの leave;ret で rsp を自分のバッファに移して偽のリターンアドレスを使わせる。
  - 適用条件: saved rbp まで数バイト溢れる、バッファのスタックアドレスが leak 済み(または同一64K内で推定可能)、win 関数等の既知アドレス

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:44 JST
- 使用アクション数: 13（official_flag_submission_browser ×1, read_only_artifact_analysis ×8, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:44 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,236 | `0ba61d8281aff838afbe497d1142f1ad6e881bbf63e4069a05990c5ebc85658e` |
| 01-00-a-slight-mistake.tar.gz | 3,804 | `541bcd8d1e1eccfb681df413aefc826dd9baea3544c74873471e47c587ed4bfb` |
| .metis-derived/2ddf0f42e6b4489485c4abfaef3a0d70.bin | 30,720 | `c452ba7670b93655cc1cc67f3f87a0b79a5beb3488e6e1d1f23b189c47a1569c` |
| .metis-derived/7504785a98fe4439aba9fe8dbc277e47.bin | 16,328 | `5438cc8365c07b5b349a90ff07925349ac81ccc67c367a35011d28f3723e6f72` |
| .metis-remote/2d34e217818243f4967ec058ad569741.recv | 142 | `11f5b7c024fa45f23650ee229d7b68b572927927deaab7fbadd00df6e91c84a8` |

### 接続先

- 34.170.146.252:42540

<sub>METIS writeup — 更新: 2026-11-24 00:44 JST</sub>
