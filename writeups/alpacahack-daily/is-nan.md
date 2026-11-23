# is NaN?

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | is-nan |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:28 JST） |
| Flag | `⟦answer:alpacahack-daily/is-nan.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, floating-point, nan, ieee754, strtoull, memcpy |
| 問題URL | https://alpacahack.com/daily/challenges/is-nan |
| METIS run | `51b4e12c5d66403097b6e1ce6d8d29a9` |

## 概要

16桁の16進数入力を strtoull で 64bit 整数に変換し、memcpy で double として解釈した値が isnan 判定を通ればフラグを表示する問題。IEEE 754 の指数部が全て1で仮数部が非ゼロのビット列を作れば NaN になり、条件を満たせる。

## 解析

入力は長さ16かつ全て16進数字で、部分文字列 deadbeef を含む必要がある。その後 strtoull(base16) で得た値を double に再解釈し、isnan で NaN かを判定する。浮動小数点の NaN は指数部 0x7ff かつ仮数部非ゼロなので、符号ビットを含む上位12bitを 7ff か fff にし、残りに deadbeef を埋めれば、文字列条件と NaN 条件を同時に満たせる。

## 解法

1. 入力を 7ffdeadbeef00000 とする（16桁、deadbeef を含む、上位が 0x7ff）。
2. strtoull で 0x7ffdeadbeef00000 になり、double 上では NaN（指数部が全1、仮数部が非ゼロ）。
3. isnan が真となり、flag.txt の内容が出力される。

```c
bits = strtoull(input, NULL, 16);
memcpy(&value, &bits, sizeof(value));
if (!isnan(value)) { puts("bad: not nan"); return 1; }
```

## 使用したスクリプト

- [is-nan-solver.py](files/is-nan/is-nan-solver.py)

## 学び・再利用できる手法

- 浮動小数点の NaN 判定は指数部が全1かつ仮数部非ゼロで成立する。上位ビットを 7ff/fff にすれば任意の下位ビットを使える。
- 文字列の制約（部分一致・桁数）と数値の制約（NaN）を同時に満たすビット列を、固定長の 16 進文字列として組み立てる。

- **IEEE 754 NaN ビットパターンの構築**（misc）: 整数入力を bit 単位で double に再解釈する場合、指数部を全1（0x7ff/0xfff）、仮数部を非ゼロにすると NaN になる。
  - 適用条件: 入力が整数として解析され、memcpy 等で浮動小数点として再解釈され、isnan 等で判定される場合
- **文字列制約と数値制約の同時充足**（misc）: 部分文字列の要求を満たしつつ数値上の性質を満たすため、上位ビットを固定し残りの桁に要求文字列を埋める。
  - 適用条件: 固定長の16進入力に部分一致条件と数値条件が同時に課される場合

## METISの記録

- 期間: 2026-11-23 19:57 JST 〜 2026-11-23 20:28 JST
- 使用アクション数: 10（official_flag_submission_browser ×1, read_only_artifact_analysis ×7, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:28 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,427 | `2cd55d097b686d2893d479330985d733d13455b8c1c5ac61933c5b540368b227` |
| 01-00-is-nan.tar.gz | 4,327 | `9b553f9b9702ac9a8efa02ea5668abc3c24d5896d9a2a9ac1bf6c8c9d36c5325` |
| .metis-derived/080021c9c5ef4d81bfe758e3f9fa93e9.bin | 30,720 | `edf5be41d96374d60dbd918d156e16cea492dc3abdf557426ea8a29988c827c9` |
| .metis-derived/91256d9acbe141cb825715c1f1a9cd2b.bin | 16,616 | `27dd23b0e2ca850e9b09dcc5fe5e64af511be626cb7f108e929a2cc8d4e25054` |
| .metis-remote/9e568e4b45704bd4ba6a4ecdf6aca664.recv | 87 | `5e726e4b909439849e34d27cd21218448aea316382f1ff5654cde6e75c35e3e9` |

### 接続先

- 34.170.146.252:5526

<sub>METIS writeup — 更新: 2026-11-23 20:28 JST</sub>
