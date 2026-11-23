# Bounds Checking

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | bounds-checking |
| カテゴリ | pwn |
| 配点 | 7.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:43 JST） |
| Flag | `⟦answer:alpacahack-daily/bounds-checking.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pwn, signed-index, integer-overflow, stack-write, saved-rip, ret2win, non-pie |
| 問題URL | https://alpacahack.com/daily/challenges/bounds-checking |
| METIS run | `7529fb0c34d84dd9a8bffb1168e18846` |

## 概要

`array[index] = value` の境界チェックが `index >= 0x100` だけで負の index を通すスタック書き込み問題。long の index を `0x103 - 2^61` にして `idx*8` を 64bit で wrap させ、saved RIP (rbp+8) を win+5 に書き換えた。canary (rbp-8) は触らないので検出されない。

## 解析

main.c は signed の index に対して上限 `index >= 0x100` しか検査しない。disassembly の store は `mov [rbp+rax*8-0x810], ...` で rbp 相対。idx*8 は 64bit で wrap するので、idx = k - 2^61 とすれば実効オフセットは k*8 - 0x810 となり、k = 0x103 で +0x8 = saved RIP を指す (0x810/8 = 0x102 が rbp+0 = saved RBP)。canary は rbp-8 にあり書き換えないため `leave; ret` で書いた値に飛ぶ。binary は non-PIE で win は 0x401236 固定。

## 解法

2 つの数値を送るだけ。win の先頭 (endbr64 + push rbp) を飛ばした win+5 を使い、fopen/puts 呼び出し時の 16 バイトアラインメントを保つ。
```python
idx = 0x103 - (1 << 61)   # array + idx*8 wraps to rbp+8 (saved RIP)
win = 0x401236 + 5        # skip endbr64+push rbp
sys.stdout.write("%d\n%d\n" % (idx, win))
```
`metis remote pipe` で本番に送って flag を得た。

## 使用したスクリプト

- [bounds-checking-solver.py](files/bounds-check/bounds-checking-solver.py)

## 学び・再利用できる手法

- 最初の本番実行は失敗した。solver が index 0x102 (= saved RBP) を使っていたためで、store 命令 `mov [rbp+rax*8-0x810]` を読み直すと saved RIP は index 0x103 だった。0x810/8 は rbp+0 であり、+1 して初めて rbp+8 になる。オフセットは「配列サイズ」ではなく実際の store 命令の変位から数える。
- signed index の上限だけの検査は、負数と乗算 wrap (idx - 2^61) で任意の rbp 相対書き込みになる。
- ret2win で関数の先頭を飛ばす (+5 など) とスタックアラインメント起因のクラッシュを避けられる。

- **signed index の上限のみの検査を負数と乗算 wrap で回避し saved RIP を書き換える**（pwn）: `if (index >= N)` だけで検査される 64bit signed index は負数を通す。さらに idx*8 が 64bit で wrap することを使い、idx = k - 2^61 とすれば実効オフセット k*8 を任意に作れる。rbp 相対の store なら saved RIP (rbp+8) を狙い撃ちでき、canary 位置を避ければ検出されない。
  - 適用条件: 配列書き込みの index が signed 64bit で、下限チェックがない。store 命令の rbp 相対変位が disassembly で分かる。書き込む値 (win アドレスなど) が既知 (non-PIE 等)。
- **ret2win で関数プロローグを飛ばしてスタックアラインメントを保つ**（pwn）: saved RIP を win 先頭に書き換えると rsp の 16 バイトアラインメントがずれ、libc 内の movaps などでクラッシュすることがある。endbr64 と push rbp を飛ばした win+5 (または ret ガジェットを挟む) で回避できる。
  - 適用条件: 戻りアドレスを関数先頭に直接書き換える exploit で、呼び先が libc 関数を呼ぶ。x86-64 SysV ABI。

## METISの記録

- 期間: 2026-11-23 09:19 JST 〜 2026-11-23 09:43 JST
- 使用アクション数: 25（official_flag_submission_browser ×1, read_only_artifact_analysis ×21, remote_service_solver_pipe ×2, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:43 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,215 | `f97ab1802b524d21a458afbe7027dc15261832bb9c36272afef9b6e55de0d920` |
| 01-00-bounds-checking.tar.gz | 4,037 | `b8fbc7a8613a7d8cbe470292162835f2b5d1c1838c96d163f2ce891019eae16e` |
| .metis-derived/53e8cf49321c43e5bda985683c4f96f6.bin | 30,720 | `2cc21a26d8a5d22fedcfb55143ad123b8b7d919f8edb78c74a8e1399c8747971` |
| .metis-derived/68bf2842213d4ae9b877f32843f22230.bin | 16,512 | `69cf34cc6977d0b9cd07f7eb2398ac7d6a81dbdd5a617cc493a40adc6f7cdee3` |
| .metis-remote/4d8d501e91384d1fb8838f2a20b66ab7.recv | 14 | `6a39211408af112de97a48eaa65a7a2b6bd54a0de7b0c3dab054f6e7820b22c9` |
| .metis-derived/4bb4bc9124a34afcbc1d0123fd55989d.bin | 30,720 | `2cc21a26d8a5d22fedcfb55143ad123b8b7d919f8edb78c74a8e1399c8747971` |
| .metis-derived/f3eb297fab3d4b3798f06d4d4841754a.bin | 30,720 | `2cc21a26d8a5d22fedcfb55143ad123b8b7d919f8edb78c74a8e1399c8747971` |
| .metis-derived/9810e5244a4047328b76496a9d736f1e.bin | 16,512 | `69cf34cc6977d0b9cd07f7eb2398ac7d6a81dbdd5a617cc493a40adc6f7cdee3` |
| .metis-remote/1a287e836b414345be510f4fb9b12693.recv | 83 | `d8d01902383c22c2a67a07d963446259c8275c3c336dbd15e1be85b3938a33b0` |

### 接続先

- 34.170.146.252:28294

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
