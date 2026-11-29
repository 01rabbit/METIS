# Re:Small e

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | re-small-e |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/re-small-e.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rsa, small-e, coppersmith |
| 問題URL | https://alpacahack.com/daily-bside/challenges/re-small-e |
| METIS run | `97cf9007fd46457a8ff2de996a49418c` |

## 概要

e = 7、n は 4096 ビット。平文はフラグを含む既知の線形変換 m = A·x + B なので、Coppersmith 法で x を求められる。

## 解法

フラグ長 L ごとに A, B を決め、(A·x+B)^7 ≡ c (mod n) を small_roots で解いた。⟦answer:alpacahack-b-side/re-small-e.md:solution#1⟧ を既知にして中身だけを未知にした。L = 43 で読める根が見つかった。

## 使用したスクリプト

- [t.sage](files/re-small-e/t.sage)

## 学び・再利用できる手法

- **既知の線形変換を含む小さい e の RSA を Coppersmith で解く**（crypto）: m = A·x + B（A, B は既知）なら (A·x+B)^e - c の小さい根を求めればよい。根の上限は n^(1/e)。既知の接頭辞と接尾辞を外すと未知部分が小さくなる。
  - 適用条件: e が小さく、平文が既知の定数と未知の短い秘密の線形結合になっている

## 参考

- https://alpacahack.com/daily-bside/challenges/re-small-e

## METISの記録

- 期間: 2026-11-29 08:31 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 364,076 | `00d54df6488a80cab9e5aa69a72e09ec0be086bd963bae327e5dc802b154840e` |
| 01-00-re-small-e.tar.gz | 1,797 | `8f18c803c640d763d35ddfe9d540e797bb67854f0625d9b0b46828c953b92af3` |

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
