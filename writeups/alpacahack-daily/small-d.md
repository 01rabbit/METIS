# Small d

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | small-d |
| カテゴリ | crypto |
| 配点 | 6 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:29 JST） |
| Flag | `⟦answer:alpacahack-daily/small-d.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rsa, wiener, continued-fraction, small-d |
| 問題URL | https://alpacahack.com/daily/challenges/small-d |
| METIS run | `cf9f0b3670834a9d9443b838ce994538` |

## 概要

1024 bit の n に対して秘密指数 d が 256 bit と小さかったので、e/n の連分数展開を使う Wiener attack で d を求めて復号した。

## 解析

d < n^0.25/3 程度なら、k/d は e/n の連分数展開の convergent として現れる（Wiener）。今回は d が 256 bit、n^0.25 も約 256 bit で境界付近だったが、実際に convergent から d を得られた。

## 解法

1. e/n を連分数展開し、各 convergent k/d について (e*d-1)%k==0 を確認する。
2. phi=(e*d-1)/k, s=n-phi+1 として、判別式 s^2-4n が完全平方数になるものを選ぶ。
3. その d で m=c^d mod n を計算する。
```python
for q in cf(e,n):
    h0,h1=h1,q*h1+h0; k0,k1=k1,q*k1+k0
    k,d=h1,k1
    if k and (e*d-1)%k==0:
        phi=(e*d-1)//k; s=n-phi+1; D=s*s-4*n
        if D>=0 and isqrt(D)**2==D: ...
```

## 使用したスクリプト

- [small-d-solver.py](files/small-d/small-d-solver.py)

## 学び・再利用できる手法

- e が n と同程度に大きい RSA では、まず d が小さいことを疑い Wiener attack を試す。
- Wiener で見つからない場合は Boneh-Durfee（d<n^0.292）を検討する。

- **連分数による小さい秘密指数の復元（Wiener attack）**（crypto）: e/n を連分数展開し、各 convergent k/d について phi=(ed-1)/k から p+q を求め、二次方程式の判別式が完全平方数になるかで正しい d を見分ける。
  - 適用条件: RSA の秘密指数 d が n^(1/4) 程度以下と小さいとき。e が n とほぼ同じ bit 長であることが手がかりになる。

## METISの記録

- 期間: 2026-11-23 09:20 JST 〜 2026-11-23 09:29 JST
- 使用アクション数: 8（official_flag_submission_browser ×1, read_only_artifact_analysis ×7）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:29 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 382,016 | `6cf53c2d6e34dc89a20418ed0ae20c342bb8e2f0c49fd276b9b2dd19654969bd` |
| 01-00-small-d.tar.gz | 972 | `b2ed25263d77b7a23e9477e777f85479aff755d6612cfd3bb4f52a8de549a276` |
| .metis-derived/bb78d5564930457994b520bd6b7ad88e.bin | 10,240 | `c3e072a9b4707e84c71cad72cad8fb8c1a648caa910b58fc47a93e220bbecb87` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
