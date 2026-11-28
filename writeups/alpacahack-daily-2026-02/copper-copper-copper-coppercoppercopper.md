# CopperCopperCopper

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | copper-copper-copper |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 00:53 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/copper-copper-copper-coppercoppercopper.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | coppersmith, rsa |
| 問題URL | https://alpacahack.com/daily/challenges/copper-copper-copper |
| METIS run | `e21b597b60bf4787933ac18f978f3fe4` |

## 概要

RSA の素因数 p の上位 312 ビットが分かっている。Coppersmith 法で残り 200 ビットを求める。

## 解法

PARI/GP の zncoppersmith(pbar + x, N, 2^200, 2^511) で根を得て p を復元し、d を計算して復号した。

## 学び・再利用できる手法

- **p の上位ビットが分かる RSA を Coppersmith 法で解く**（crypto）: 未知の下位ビットが N^(1/4) 未満なら f(x)=pbar+x の小さな根が求まり、p が分かる。
  - 適用条件: p の上位ビットが漏れており、未知部分が N の 1/4 乗より小さい

## 参考

- https://alpacahack.com/daily/challenges/copper-copper-copper

## METISの記録

- 期間: 2026-11-29 00:43 JST 〜 2026-11-29 00:53 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 00:53 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 385,496 | `28d8994b34836fca726ad7d3a36818799b5d1a0138d123096b844528e6749fe4` |
| 01-00-copper-copper-copper.tar.gz | 919 | `14e26a36ae26b01d0a2641527b28f2c88f037248afe5fcd2bf8346d9f82f7098` |

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
