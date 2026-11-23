# Small N

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | small-n |
| カテゴリ | crypto |
| 配点 | 3 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:29 JST） |
| Flag | `⟦answer:alpacahack-daily/small-n.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rsa, factorization, pollard-rho, small-prime |
| 問題URL | https://alpacahack.com/daily/challenges/small-n |
| METIS run | `67a92888ec98490ba3b340fc69594bb7` |

## 概要

RSA の n が 512 bit 素数と 32 bit 程度の小さな素数の積だったので、Pollard rho で n を素因数分解し、phi から d を求めて復号した。

## 解析

n=p*q のうち q が約 32 bit と極端に小さく、n の bit 長が通常より短かった。q が小さいと Pollard rho（期待計算量は O(sqrt(q))）ですぐに因数が見つかる。

## 解法

1. f(v)=v^2+k mod n で Pollard rho を回し、gcd(|x-y|, n) から非自明な因数を得る（k は失敗したら変える）。
2. p*q==n を確認し、phi=(p-1)(q-1), d=e^-1 mod phi を計算する。
3. m=c^d mod n を bytes に変換し、pow(m,e,n)==c で確認する。
```python
x=y=2;d=1;f=lambda v:(v*v+k)%n
while d==1:
    x=f(x);y=f(f(y));d=gcd(abs(x-y),n)
```

## 使用したスクリプト

- [small-n-solver.py](files/small-n/small-n-solver.py)

## 学び・再利用できる手法

- n の bit 長が不自然に短い、または素因数の大きさが偏っている RSA は、まず Pollard rho や ECM で小さい因数を探す。
- 復号後は再暗号化して c と一致するかを確認する。

- **小さい素因数を持つ RSA 法の Pollard rho による分解**（crypto）: 素因数の一方が数十 bit 程度と小さい RSA の n を Pollard rho で分解し、phi から秘密指数を求めて復号する。計算量は小さい方の素因数の平方根程度。
  - 適用条件: RSA の公開値 n, e, c が与えられ、n の素因数のどれかが小さい（目安 64 bit 以下）か、n 全体の bit 長が通常より短いとき。

## METISの記録

- 期間: 2026-11-23 09:19 JST 〜 2026-11-23 09:29 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:29 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 382,314 | `a34a771d3e3987c6055cc3208e400bc97402dd2b29870b2d5040240ba2eae5c2` |
| 01-00-small-n.tar.gz | 563 | `ed56344397b2b118dfcb323293bc8b148f84d03e961426a59ef1e1fa19268111` |
| .metis-derived/5b5aca0fc49c4839b94f23ad15e15d05.bin | 10,240 | `e118f60507d6fd04a1684063f08f39c9f9234d264d502da4f5384d0ec89f60f2` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
