# Small e

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | small-e |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:04 JST） |
| Flag | `⟦answer:alpacahack-daily/small-e.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rsa, small-e, integer-root |
| 問題URL | https://alpacahack.com/daily/challenges/small-e |
| METIS run | `bbf2feb9009c42c8a2ed3ee9ce9ab286` |

## 概要

RSA で e=5 と小さく、フラグが短いため m^5 < n となり mod n の還元が起きない。c の整数 5 乗根を取るだけで平文が復元できる。

## 解析

フラグは 50 文字未満(400 bit 未満)なので m^5 は約 2000 bit で、n(2048 bit) を超えない。したがって c = m^5 がそのまま整数として成立し、素因数分解は不要。

## 解法

c の整数 5 乗根を二分探索(または integer_root)で求め、m**5==c を確認して bytes に変換する。lo,hi=0,1<<2048 で mid**5<c を二分探索。

## 使用したスクリプト

- [small-e-solver.py](files/small-e/small-e-solver.py)

## 学び・再利用できる手法

- 小さい e では m^e < n かを最初に確認する
- 整数 e 乗根は素因数分解不要で検証も m**e==c で簡単

- **小さい公開指数 RSA の整数 e 乗根**（crypto）: パディング無しで m^e < n のとき、暗号文の整数 e 乗根が平文になる。
  - 適用条件: e が小さく平文が短い(m^e<n)、パディング無し。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:04 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×5）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:04 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 380,808 | `3651ac84a1180b7654620ab5a41c604cf6eb2715704c03bae1d9a2e9527aca26` |
| 01-00-small-e.tar.gz | 1,054 | `33c20a1d29f9e8f9d537d8e219e609d084c28b4b684ee1d5f8df0a7964cc97d5` |
| .metis-derived/df685c2804be4233b73a58b75a4ea1e4.bin | 10,240 | `8f2c9d900684f37f2d6e1dfd2e7d8d6c67550b60d591a3884f0a8e866bd68ab0` |

<sub>METIS writeup — 更新: 2026-11-24 12:04 JST</sub>
