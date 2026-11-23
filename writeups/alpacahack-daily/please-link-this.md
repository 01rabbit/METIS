# Please Link This

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | please-link-this |
| カテゴリ | pwn |
| 配点 | 6.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:44 JST） |
| Flag | `⟦answer:alpacahack-daily/please-link-this.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pwn, got-overwrite, relro, negative-index, non-pie, system |
| 問題URL | https://alpacahack.com/daily/challenges/please-link-this |
| METIS run | `58df4822c9904a77b115aecae73ed192` |

## 概要

配列書き込みの境界チェックが `pos >= 100` だけで負の pos が通る no-PIE / Full RELRO バイナリ。`.got.plt` 末尾がページ境界にないため RELRO が 0x404000 以降の GOT を保護しきれず、puts@GOT (pos=-12) を system@plt に書き換えて最後の puts("/bin/sh; ...") を system 実行にした。

## 解析

chal.c は `values[pos] = val` に対して `pos >= 100` のみ検査し、負の pos で values (0x404060) より前を書ける。checksec 上は Full RELRO だが、`.got.plt` は 0x404028 で終わりページ整列していない。RELRO (PT_GNU_RELRO) の mprotect はページ単位に切り捨てられるため 0x404000 以降の GOT エントリ (puts, setbuf, system, printf, scanf) は書き込み可能のまま。puts@GOT = 0x404000 = values - 12*8。プログラムは最後に `puts("/bin/sh; is this what you need?")` を呼ぶので、これを system にすれば sh が起動する。

## 解法

pos=-12, val=system@plt (0x4010a4) を送り、得たシェルで cat する。
```python
w(b"-12\n"); time.sleep(0.5)
w(b"%d\n" % 0x4010a4); time.sleep(1)
w(b"cat /flag.txt\n")
```
sandbox (qemu) でシェル取得を確認後、`metis remote pipe` で本番の flag を得た。

## 使用したスクリプト

- [please-link-this-solver.py](files/please-link-/please-link-this-solver.py)

## 学び・再利用できる手法

- Full RELRO 表示でも、GOT がページ境界をまたぐと末尾ページ分は書き込み可能のまま残ることがある。セクションアドレスと PT_GNU_RELRO の範囲を実際に照合する。
- 引数が "/bin/sh; ..." の puts は GOT を system に向けるだけでシェルになる。

- **RELRO の保護範囲がページ単位で切り捨てられる点を突いた GOT overwrite**（pwn）: PT_GNU_RELRO の読み取り専用化はページ単位で行われるため、.got.plt の末尾がページ境界を越えている場合、そのページに載った GOT エントリは Full RELRO でも書き込み可能のまま残る。セクションヘッダと RELRO セグメント範囲を比較して書ける GOT を特定し、system@plt などに向ける。
  - 適用条件: 任意または相対の書き込みプリミティブがある。no-PIE または GOT アドレスが既知。.got.plt が RELRO 範囲の終端ページをはみ出している。
- **負の配列 index による固定アドレスへの相対書き込み**（pwn）: 上限だけを検査する signed index の配列書き込みは、配列より前のグローバル (GOT 等) への書き込みになる。(target - base)/要素サイズ で index を計算する。
  - 適用条件: 配列がグローバル/固定アドレスにあり index の下限チェックがない。

## METISの記録

- 期間: 2026-11-23 09:20 JST 〜 2026-11-23 09:44 JST
- 使用アクション数: 14（official_flag_submission_browser ×1, read_only_artifact_analysis ×10, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:44 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,246 | `573f037e77931159b18b99096f4d4e436a6eb4782aaa2812f9b401dc69b81839` |
| 01-00-please-link-this.tar.gz | 3,803 | `5c636051a95d398184324fa8ab6ed6dcb26dc2f3fbd21564ed3637a7761d0b34` |
| .metis-derived/643c6c2405544137aea10bd6ee3d6d85.bin | 30,720 | `7e6a3acb84d355757bf3fe11c02ade00d46b6f7559b70e7f6d16fb0f339d2f3e` |
| .metis-derived/292769eadd9f4ab6a26cd7ff313a99ff.bin | 16,248 | `322ba36c9fc337505962a87dba38f151aeeba6e37624f47885351f96e2c35db9` |
| .metis-remote/9948f121e4124cf0a8e1839bb4bfa5c4.recv | 670 | `782a4c4f8d8de169b3a78ed5c4bd0f83acca56a2ece1d8461da4545424921c1a` |

### 接続先

- 34.170.146.252:58665

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
