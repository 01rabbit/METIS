# Lazy RSA

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | lazy-rsa |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 23:57 JST） |
| Flag | `⟦answer:alpacahack-daily/lazy-rsa.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | RSA, hint, quadratic |
| 問題URL | https://alpacahack.com/daily/challenges/lazy-rsa |
| METIS run | `e2a0534c278d45a385f44c0e01eb01d1` |

## 概要

RSA の n=pq と線形ヒント hint=12345p+6789q から、二次方程式で p,q を復元して復号する。

## 解析

hint = a*p + b*q のとき x=a*p, y=b*q は x+y=hint, x*y=ab*n を満たす。つまり x,y は t^2 - hint*t + ab*n = 0 の根で、判別式は完全平方になる。

## 解法

D = isqrt(hint^2 - 4*12345*6789*n) を計算し、x=(hint+D)/2, y=(hint-D)/2。p=x/12345, q=y/6789 (順序が逆なら入れ替え)。p*q==n を確認し、d=e^-1 mod (p-1)(q-1) で pow(c,d,n) を復号する。

## 学び・再利用できる手法

- 素因数の線形結合のヒントは和と積の連立から二次方程式に落とす
- p*q==n で復元結果を必ず検証する

- **線形ヒントからの RSA 素因数復元**（crypto）: a*p+b*q が既知なら、和 hint と積 ab*n から二次方程式を解いて p,q を得る。
  - 適用条件: n=pq と、既知係数 a,b による p,q の線形結合が公開されているとき。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-23 23:57 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 23:57 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 380,433 | `1d65a1716458b3f52d1a6a1d58e6eeeb0638d9233626982560ea2186288808fb` |
| 01-00-lazy-rsa.tar.gz | 872 | `38a52414b4deb093cf8e029a9e66434a83c2cb399b3fe4b922995b14ef36fcfd` |
| .metis-derived/a5a77deb09b74ed99b25638b72ed5631.bin | 10,240 | `7ee1d741f57840743b312b4a6c0301110cd06352170e1eed22d0674621b3ffca` |

<sub>METIS writeup — 更新: 2026-11-23 23:57 JST</sub>
