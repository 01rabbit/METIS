# Equation Cipher

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | equation-cipher |
| カテゴリ | crypto |
| 配点 | 4 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:29 JST） |
| Flag | `⟦answer:alpacahack-daily/equation-cipher.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | polynomial, rational-root, number-theory |
| 問題URL | https://alpacahack.com/daily/challenges/equation-cipher |
| METIS run | `f62303a4717d4fc5b85e214c1f0ffd5f` |

## 概要

フラグの各文字 c_i と i 番目の素数 p_i から作った一次式 (p_i*x - ord(c_i)) の積を展開した 30 次多項式の係数が与えられた。各因子の有理根 c_i/p_i を整数演算で判定してフラグを読み、多項式を作り直して全係数が一致することを確認した。

## 解析

多項式は prod_{i}(p_i*x - ord(c_i)) で、根は ord(c_i)/p_i という有理数になる。p^30*f(c/p)=sum a_k c^k p^(30-k)=0 という整数の式で根かどうかを厳密に判定できる。ただし 45/5 と 99/11 のように値の等しい分数があるため、ある素数で見つかった根が別の素数にも当てはまる。最初に一致した文字を採用する方法では2箇所で誤った。

## 解法

1. 出力の多項式文字列から係数 a_k を取り出す。
2. 最初の 30 個の素数 p ごとに、印字可能な文字 c について sum a_k c^k p^(30-k)==0 を調べる。
3. 曖昧な位置は読める文字列になるよう補正し、候補フラグから prod(p_i*x-ord(c_i)) を作り直して、31 個の係数がすべて一致することを確認する。
```python
for p in ps[:30]:
    for c in range(32,127):
        if sum(a*c**k*p**(30-k) for k,a in co.items())==0: f+=chr(c);break
```

## 使用したスクリプト

- [equation-cipher-solver.py](files/equation-cip/equation-cipher-solver.py)

## 学び・再利用できる手法

- 有理根の候補を判定するときは、分母を掛けて整数の式にし、浮動小数点を使わない。
- 約分すると同じ値になる分数があると根の対応が一意に決まらない。最後に式を作り直して係数が完全一致するかを確認する。

- **一次因子の積で作られた多項式の有理根による復元**（crypto）: 秘密の値を一次因子 (a_i*x - b_i) の積として埋め込んだ多項式から、既知の分母候補ごとに整数化した式で有理根 b_i/a_i を判定して値を復元する。復元後は多項式を作り直して係数の完全一致を確認する。
  - 適用条件: 多項式の整数係数が与えられ、各根の分母（素数の列など）が推定でき、分子が印字可能文字などの小さい範囲にあるとき。約分で値が等しくなる場合があるため、最後に再構成して検証する。

## METISの記録

- 期間: 2026-11-23 09:20 JST 〜 2026-11-23 09:29 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×5）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:29 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 384,780 | `b6ab42b53f1cac96c8c5efd574454ba55a2e9672028ac02f2fb903e37d78ecfe` |
| 01-00-equation-cipher.tar.gz | 1,490 | `de35795d63e2b8b474ad9ffedf6430371dd1a51196aa9e4801432be95e8c6036` |
| .metis-derived/0418e51205264dfb824d5c4990a91dc4.bin | 10,240 | `6001fdc1771032039f2fb1293a6ba6dc10006ac323e3272f91f208128536b448` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
