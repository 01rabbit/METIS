# I cannot decrypt RSA

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | i-cannot-decrypt-rsa |
| カテゴリ | crypto |
| 配点 | 5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:29 JST） |
| Flag | `⟦answer:alpacahack-daily/i-cannot-decrypt-rsa.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rsa, phi-leak, quadratic, wrong-phi |
| 問題URL | https://alpacahack.com/daily/challenges/i-cannot-decrypt-rsa |
| METIS run | `2089c4b578b2457dbf0a0b121b6b13e2` |

## 概要

復号側が phi=(p+1)(q+1) という誤った値を使っており、その phi が公開されていた。phi から p+q を求めて n を素因数分解し、誤った復号結果 m'=m^(e*d) を正しい phi の逆指数で元に戻してフラグを得た。

## 解析

phi=(p+1)(q+1)=n+p+q+1 なので、p+q=phi-n-1 が漏れている。p, q は t^2-(p+q)t+n=0 の解として求まる。誤った d で計算された出力は m^(e*d) mod n で、gcd(e*d,(p-1)(q-1))=1 だったので逆指数で m に戻せた。

## 解法

1. s=phi-n-1 として二次方程式を解き、p, q を求めて p*q==n を確認する。
2. d=e^-1 mod phi（誤った phi）、x=e*d を計算する。
3. 正しい φ=(p-1)(q-1) について gcd(x,φ)=1 を確認し、m=m'^(x^-1 mod φ) mod n を計算する。
```python
s=phi-n-1; D=isqrt(s*s-4*n)
p=(s+D)//2; q=(s-D)//2
m=pow(mp,pow(e*d,-1,(p-1)*(q-1)),n)
```

## 使用したスクリプト

- [i-cannot-decrypt-rsa-solver.py](files/i-cannot-dec/i-cannot-decrypt-rsa-solver.py)

## 学び・再利用できる手法

- (p+1)(q+1) のように n と p+q だけで表せる値が漏れると、二次方程式で素因数分解できる。
- 誤った鍵で処理された出力は、全体として既知の指数の冪写像になっていることが多いので、逆指数で戻せるか確認する。

- **p+q の漏洩からの RSA 素因数分解**（crypto）: n と p+q（または (p±1)(q±1) のように n と p+q で表せる値）が分かれば、t^2-(p+q)t+n=0 を解いて p, q を求められる。
  - 適用条件: n とともに p+q を含む対称式（誤った φ 計算の結果など）が公開されているとき。
- **誤った秘密指数で変換された RSA 出力の逆冪による復元**（crypto）: 誤った φ から作った d で復号した値は m^(e*d) mod n になる。素因数分解して真の φ を得たうえで e*d と φ が互いに素なら、逆指数を掛けて元の平文に戻せる。
  - 適用条件: 誤った鍵で冪乗した結果と n の素因数分解（または真の φ）が得られ、指数と真の φ の gcd が 1（または小さい）であるとき。

## METISの記録

- 期間: 2026-11-23 09:21 JST 〜 2026-11-23 09:29 JST
- 使用アクション数: 1（official_flag_submission_browser ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:29 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 385,536 | `febe71e0173e866612b0a2b9e7ac23e5e787e438194a908629175fcd70078d38` |
| 01-00-i-cannot-decrypt-rsa.tar.gz | 1,010 | `8eae388b93bdd132602969cfd01ead040c9091b9d905a03bdee19fbecb39a01e` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
