# alpacker

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | alpacker |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:14 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/alpacker.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rev, packer, shellcode, x86-64 |
| 問題URL | https://alpacahack.com/daily/challenges/alpacker |
| METIS run | `6367caafa883468aa8011e3a0ff2b3ad` |

## 概要

.data に置かれた 0x11b バイトを RWX の mmap 領域にコピーし、各バイトに 0x73 を掛けて復号してから実行するパッカー。復号後のコードは入力36文字を1文字ずつ即値と比較するだけなので、即値を並べれば flag になる。

## 解析

main は fgets で入力を読み、改行を除いて長さが36かを確かめる。続いて mmap(RWX, 0x11b) した領域に vaddr 0x4020（ファイルオフセット 0x3020）から memcpy し、各バイトに 0x73 を掛ける（mod 256）。そのバッファを call rdx で呼び、rdi には入力の先頭が入る。init_array は標準の frame_dummy だけで、ほかに仕掛けはない。

## 解法

solve_l1.py でプログラムと同じ乗算を静的に適用して復号し、r2 -a x86 -b 64 で 0x11b バイトを逆アセンブルした。cmp byte [rdi+i], imm が36個並ぶので、即値を添字順に並べると flag になる。metis sandbox run でこの文字列を標準入力に渡し、flag: correct! が出ることを確かめた。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [solve_l1.py](files/alpacker/solve_l1.py)

## 学び・再利用できる手法

単純な乗算パッカーは逆変換を書く必要がない。プログラムと同じ演算を静的に適用すれば復号後のコードが得られる。

- **自己復号コードを同じ演算で静的に復号して読む**（rev）: 埋め込みバイト列を実行前にバイト単位の演算（乗算、XOR など）で戻すパッカーは、その演算を Python で同じように適用し、結果を逆アセンブルすれば中身が読める。
  - 適用条件: mmap した RWX 領域に定数データをコピーし、単純な変換をかけてから call する構造の ELF。復号後が1文字ずつの比較なら即値を並べるだけで入力が復元できる。

## 参考

- https://alpacahack.com/daily/challenges/alpacker

## METISの記録

- 期間: 2026-11-26 17:02 JST 〜 2026-11-26 17:14 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:14 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,476 | `e9393301ec307252d8e5702019f53ed7b5d06b46b384d8fb1d4784ec6e657e40` |
| 01-00-chal | 14,776 | `52da3168780016a1a1516f048e1f0c2cbe429ca0ab2fa3a0e7fadcd95f1d7ef6` |

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
