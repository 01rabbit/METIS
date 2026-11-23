# reused n

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | reused-n |
| カテゴリ | crypto |
| 配点 | 5.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:29 JST） |
| Flag | `⟦answer:alpacahack-daily/reused-n.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rsa, common-modulus, extended-euclid, integer-root |
| 問題URL | https://alpacahack.com/daily/challenges/reused-n |
| METIS run | `cc3d5868edc249e288016f72fbec5efc` |

## 概要

同じ平文を同じ n で、e1=1234 と e2=5678 の2つの指数で暗号化していた（common modulus）。gcd(e1,e2)=2 なので、拡張ユークリッドで m^2 を復元し、整数平方根で m を得た。

## 解析

同じ n で 2 つの指数 e1, e2 を使った暗号文 c1, c2 がある。a*e1+b*e2=g を満たす a, b を使うと c1^a*c2^b = m^g mod n になる。今回は g=2 なので m^2 が得られ、平文が短く m^2<n だったため mod n の影響を受けずに整数として平方根を取れた。

## 解法

1. 拡張ユークリッドで a*e1+b*e2=2 を満たす (a,b) を求める（負の指数は Python の pow が逆元として処理する）。
2. m2=c1^a*c2^b mod n を計算する。
3. m=isqrt(m2) を求め、m*m==m2 を確認してから bytes に変換する。
```python
g,a,b=eg(e1,e2)
m2=pow(c1,a,n)*pow(c2,b,n)%n
m=math.isqrt(m2)
```

## 使用したスクリプト

- [reused-n-solver.py](files/reused-n/reused-n-solver.py)

## 学び・再利用できる手法

- 同じ n で異なる e を使った暗号文が2つあれば common modulus attack を試す。
- gcd(e1,e2)>1 のときは m^g が得られる。m^g<n なら整数の g 乗根で m を取り出せる。

- **共通法 RSA 攻撃（gcd(e1,e2)>1 の場合を含む）**（crypto）: 同じ平文を同じ法 n と異なる公開指数で暗号化した暗号文の組から、拡張ユークリッドの係数を指数にして m^g（g=gcd(e1,e2)）を復元する。g>1 でも m^g<n なら整数の g 乗根で平文を得られる。
  - 適用条件: 同じ n、同じ平文に対して異なる e で作った暗号文が2つ以上あり、gcd(e1,e2) が 1 か、平文が十分短い小さな値であるとき。

## METISの記録

- 期間: 2026-11-23 09:19 JST 〜 2026-11-23 09:29 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×5）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:29 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 381,910 | `ec79db38cbc9b6acf456ddbcaa6b0a85e9bf35817d89bd765d5b86584639e044` |
| 01-00-reused-n.tar.gz | 1,438 | `5a2b53e799d6f97501d69feda5e11711866b1ce59215aa8bac3e768e715c1b49` |
| .metis-derived/68543f52a4f1493ebfd5e76eb24a8238.bin | 10,240 | `d38a4101906c49fb651210c59766381be3cfccba76cce20a0dac0d374c3d5ce5` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
