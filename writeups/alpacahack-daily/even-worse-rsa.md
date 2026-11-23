# Even Worse RSA

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | even-worse-rsa |
| カテゴリ | crypto |
| 配点 | 6.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:29 JST） |
| Flag | `⟦answer:alpacahack-daily/even-worse-rsa.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rsa, prime-modulus, gcd-e-phi, nth-root, cantor-zassenhaus |
| 問題URL | https://alpacahack.com/daily/challenges/even-worse-rsa |
| METIS run | `250277d64f4d4744a2dc611f459c9048` |

## 概要

法が素数 p そのもので、e=65538 のため gcd(e,p-1)=6 となり、通常の逆元では復号できなかった。まず m^6 を求め、mod p で x^6=y の6つの根を Cantor-Zassenhaus で求めた。その中からフラグを選んだ。

## 解析

法が素数なので phi=p-1 は分かる。しかし e と p-1 が互いに素でなく g=6 なので、e の逆元が存在しない。e/g は (p-1)/g と互いに素なので、c^(inv(e/g)) mod p で y=m^g を得られる。あとは有限体上で g 乗根をすべて求めればよい。

## 解法

1. g=gcd(e,p-1)=6 を計算し、y=c^(inv(e/g mod (p-1)/g)) mod p を求める。
2. 多項式 x^6-y を GF(p) 上で Cantor-Zassenhaus（ランダムな a について gcd(f, (x+a)^((p-1)/2)-1) で分解）を使って根に分解する。
3. 各根を bytes に変換し、フラグ形式のもの、かつ pow(r,e,p)==c を満たすものを選ぶ。
```python
y=pow(c,pow(e//g,-1,(p-1)//g),p)
f=[(-y)%p,0,0,0,0,0,1]  # x^6 - y
for r in roots(f): ...
```

## 使用したスクリプト

- [even-worse-rsa-solver.py](files/even-worse-r/even-worse-rsa-solver.py)

## 学び・再利用できる手法

- gcd(e,phi)>1 のときは、e/g で m^g まで戻してから g 乗根を列挙する。
- 素数を法とする場合、根は Cantor-Zassenhaus で求められる。sage が無くても純 Python で実装できる。

- **gcd(e, φ)>1 の RSA 型暗号での g 乗根列挙による復号**（crypto）: e と φ が互いに素でないとき、e/g の逆元で m^g を求める。そのあと有限体上の多項式 x^g - y を Cantor-Zassenhaus 等で分解して g 個の根を列挙し、平文の形式から正しいものを選ぶ。
  - 適用条件: φ（素数法なら p-1）が計算でき、g=gcd(e,φ) が小さく、平文の形式（接頭辞など）で候補を見分けられるとき。

## METISの記録

- 期間: 2026-11-23 09:21 JST 〜 2026-11-23 09:29 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:29 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,594 | `c2b2703a32b5ffad47d6c1457bc0bef8b9436c8a650d47c634b20cd102fbee93` |
| 01-00-even-worse-rsa.tar.gz | 570 | `0b3d8dfb7e865191560ad290e7c9d37edb060368c5bcd4755993a1acaadca62a` |
| .metis-derived/da40f09bf8f0414b82559f144e217475.bin | 10,240 | `cac6e2779d9480661244b84d971df733db81ab4d1c3f0582ffaef5a747a5ed7d` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
