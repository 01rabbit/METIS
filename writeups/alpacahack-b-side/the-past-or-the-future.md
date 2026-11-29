# The past or the future?

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | the-past-or-the-future |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/the-past-or-the-future.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | mt19937, rng, state-recovery |
| 問題URL | https://alpacahack.com/daily-bside/challenges/the-past-or-the-future |
| METIS run | `9afcb43b2fd04f41a74a2fb88fe0ecfe` |

## 概要

Python の MT19937 の出力 624 個から内部状態を復元し、未来の出力と、見せられる前の過去の出力を当てる。

## 解法

present の出力 624 個を untemper して状態を得た。未来は前進させて計算した。過去は x[n+624] = x[n+397] ^ twist(x[n], x[n+1]) を逆に解き、上位ビットと下位 31 ビットを別々の式から求めた。

## 使用したスクリプト

- [solve.py](files/the-past-or-/solve.py)

## 学び・再利用できる手法

metis remote pipe の solver は stdout がサーバーへの送信になる。答えは stderr に出す。

- **MT19937 の状態を逆算して過去の出力を求める**（crypto）: twist の式は x[n] の上位 1 ビットと x[n+1] の下位 31 ビットだけを使う。連続する出力から 2 本の式を立てれば、見えていない過去の状態語も復元できる。
  - 適用条件: 連続する 624 個の 32 ビット出力が得られ、それより前の出力を問われる

## 参考

- https://alpacahack.com/daily-bside/challenges/the-past-or-the-future

## METISの記録

- 期間: 2026-11-29 08:31 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×2, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 370,030 | `9dd8f2cf8da47191e8c6940af511663d0844168d1590793d5d1a101eca36700d` |
| 01-00-the-past-or-the-future.tar.gz | 1,225 | `433e7adfdb6e980a44de4b528ee8cc3848b0b478af40f8917e2467c81197934a` |
| .metis-remote/f91eed5971a1425c94ead239e6b75836.recv | 14,594 | `d96557e60d953ec7d9e3ab9e2bcfbf2adaaa7826de3d66f6b3b555173abae121` |

### 接続先

- 34.170.146.252:29887

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
