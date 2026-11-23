# multi-xor

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | multi-xor |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:05 JST） |
| Flag | `⟦answer:alpacahack-daily/multi-xor.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | xor, brute-force, byte-wise, linear-map |
| 問題URL | https://alpacahack.com/daily/challenges/multi-xor |
| METIS run | `a15b00e7deed4098919fe5bf116dc0cc` |

## 概要

各バイトに独立に適用される GF(2) 線形写像 f, g を40ラウンド回し、ラウンド鍵を全て公開している暗号。f 単体では非単射でも、f と g の観測を組み合わせるとバイトごとに一意に決まる。

## 解析

f_byte, g_byte はバイト内で閉じた変換で、鍵も全て出力に含まれる。状態は各バイト独立なので、平文1バイトにつき256通りしかない。f 側だけでは複数候補が残るが、g 側の暗号文との交差で一意になる (chall の combined_is_unique が保証)。

## 解法

各位置 j について x in 0..255 を総当たりし、40ラウンド (x=f(x)^fk[i][j]) の結果が cipher_f[j]、同様に g が cipher_g[j] と一致する x を選ぶ。候補の積集合が1つになる。

## 学び・再利用できる手法

- 鍵が全公開なら状態空間が小さい位置ごとに総当たりが最速
- 非単射な変換でも複数の観測を交差させると復元できる

- **複数の非単射変換の観測を交差させる位置別総当たり**（crypto）: バイト独立な変換と既知鍵なら各バイト256候補を全試行し、複数の暗号文の一致で絞る。
  - 適用条件: 状態がバイト単位で独立、ラウンド鍵が既知

## METISの記録

- 期間: 2026-11-23 19:57 JST 〜 2026-11-23 20:05 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:05 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 381,939 | `c1693e512904c4164ec85ae1e9433257fbbc5965b414e697273c5e0bc9ac0c42` |
| 01-00-multi-xor.tar.gz | 5,100 | `c1cdc42bf82a4a7587a87b266c2e1826056c408272adc26ed4173027859dc64d` |
| .metis-derived/ce1db2e5e7f944e5886e810468cb2f96.bin | 20,480 | `148eb34d07e373b27722b966c64fb57575f6ec62d541e585945c9e17382d650b` |

<sub>METIS writeup — 更新: 2026-11-23 20:05 JST</sub>
