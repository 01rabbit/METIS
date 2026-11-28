# Complete RSA

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily B-SIDE remaining |
| 問題番号 | complete-rsa |
| カテゴリ | Crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 07:52 JST） |
| Flag | `⟦answer:alpacahack-daily-b-side-remaining/complete-rsa.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto, rsa, sparse-prime, polynomial-factorization |
| 問題URL | https://alpacahack.com/daily-bside/challenges/complete-rsa |
| METIS run | `11c27c9b4c0744b78bacba2656c4d557` |

## 概要

512 bit ごとに下位 192 bit だけが非ゼロとなる RSA 素数を、基数 2^512 の整数係数多項式として扱い、法 n の limb 列を因数分解して p, q を復元した。公式 AlpacaHack 画面で正解を確認済み。

## 解析

random_prime() は各ループで 512 bit 左シフトし、そのブロックの下位 192 bit だけに乱数を置く。B=2^512 とすると p=sum(a_i B^i), q=sum(b_i B^i) と表せ、各係数は 192 bit 未満である。積の各係数は高々8個の192 bit同士の積の和なので387 bit未満となり、512 bitの基数Bを超えない。このため n の基数B表現には桁上がりがなく、各 limb は多項式 N(x)=(sum a_i x^i)(sum b_i x^i) の整数係数そのものになる。

## 解法

n を基数 2^512 に分解し、その limb を係数とする N(x) を ZZ[x] 上で因数分解する。得られた2個の7次因子へ x=2^512 を代入して p,q を復元し、p*q==n を確認する。その後 phi=(p-1)(q-1)、d=e^{-1} mod phi を計算して c を復号した。ソルバーは METIS sandbox（ネットワークなし、ホストマウントなし）で実行し、復元因子の積と復号結果を検証した。

## 使用したスクリプト

- [solve_complete_rsa.py](files/complete-rsa/solve_complete_rsa.py)

## 学び・再利用できる手法

巨大な疎な整数の積は、ブロック間で桁上がりが起きない条件を確認できれば、通常の整数因数分解ではなく係数多項式の因数分解へ変換できる。

- **Carry-free limb convolution to polynomial factorization**（crypto）: 疎な基数表現を持つ因数の積を、桁上がりのない係数畳み込みとして整数係数多項式へ持ち上げ、因数分解して元の整数因数を復元する。
  - 適用条件: 各因数の limb 幅と個数から、すべての畳み込み係数が基数未満であり桁上がりしないと証明できること。

## METISの記録

- 期間: 2026-11-29 07:50 JST 〜 2026-11-29 07:52 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×3, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 07:52 JST | correct | 1 |

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-11-29 07:51 JST | supported | Treat sparse 512-bit limbs as polynomial coefficients | Each prime has eight 192-bit coefficients in base 2^512; convolution coefficients fit below the base, and integer polynomial factorization recovered p*q=n and decrypted a structured Alpaca flag |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 364,230 | `5b1f5cfe38211bcb3737483aa509e28e9be9bc3bbf18f53717313c3b15f2e2fe` |
| 01-00-complete-rsa.tar.gz | 2,896 | `cd7f5da150a4180c826a23fea6f2448325f8b76990c78e1134efad7b0b5c7237` |

<sub>METIS writeup — 更新: 2026-11-29 07:53 JST</sub>
