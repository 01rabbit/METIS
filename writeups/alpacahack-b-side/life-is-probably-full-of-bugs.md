# Life is probably full of bugs

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | life-is-probably-full-of-bugs |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/life-is-probably-full-of-bugs.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rsa, 4p-1, elliptic-curve, factoring |
| 問題URL | https://alpacahack.com/daily-bside/challenges/life-is-probably-full-of-bugs |
| METIS run | `57bbb90ba8424949846640870214a943` |

## 概要

素数 p が 4p = 1 + 3V^2 の形をしていた。CM 判別式 -3 の楕円曲線を使う Cheng の 4p-1 法で n を素因数分解した。

## 解法

mod n でランダムな y^2 = x^3 + b 上の点 P に [n]P をアフィン座標で計算した。逆元が取れないときの gcd(x, n) が p になる（8 本目の曲線、約 22 秒）。q = n/p から秘密鍵を作り復号した。

## 使用したスクリプト

- [s.py](files/life-is-prob/s.py)

## 学び・再利用できる手法

- **4p-1 = DV^2 の素因数を CM 曲線で分解する（Cheng の 4p-1 法）**（crypto）: 4p = 1 + D·V^2 なら、判別式 -D の CM 曲線のどれかの位数が p になる。mod n で [n]P を計算すると、逆元が取れない箇所で p が現れる。
  - 適用条件: RSA の素数生成が p = (D·V^2+1)/4 のような特殊形をしている（D は 3 など小さい）

## 参考

- https://alpacahack.com/daily-bside/challenges/life-is-probably-full-of-bugs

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
| 00-problem.html | 364,412 | `c1bad5852f9963931401f03ba79bfcd0608e1f6c17de1a222628ae96f80c6a9f` |
| 01-00-life-is-probably-full-of-bugs.tar.gz | 1,578 | `10b17b699f9be598a73df7d10c5c68f197d3f5d54566da599533f17ef45b5859` |

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
