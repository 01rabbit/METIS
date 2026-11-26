# encrypted-p

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | encrypted-p |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:14 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/encrypted-p.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto, rsa, gcd |
| 問題URL | https://alpacahack.com/daily/challenges/encrypted-p |
| METIS run | `6e4f435826d24a029e863d1c5dae84e8` |

## 概要

RSA で素因数 p そのものも同じ公開鍵で暗号化して出力している。p^e mod n は p の倍数なので gcd(c2, n) = p となり、n を分解して c1 を復号した。

## 解析

chal.py は512ビットの素数 p, q で n = pq、e = 65537 とし、c1 = m^e mod n と c2 = p^e mod n を出力する。p は p^e も n も割り切るので、p^e mod n も p の倍数になる。

## 解法

p = gcd(c2, n)、q = n // p とし、p*q == n を確かめた。d = pow(e, -1, (p-1)*(q-1))、m = pow(c1, d, n) で復号すると可読な flag 形式の文字列になった。オフラインで完結するので、Daybreak は候補ファイルの値を提出するだけだった。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 学び・再利用できる手法

素因数や秘密値に依存する量が同じ n で暗号化されていたら、まず gcd(c, n) を試す。

- **秘密の素因数を暗号化した値と n の gcd で素因数分解する**（crypto）: c = p^e mod n は p の倍数になるので、gcd(c, n) がそのまま p を与える。より一般に、n と公約数を持つ値が暗号文として出ていれば gcd で分解できる。
  - 適用条件: RSA の出力に、素因数やその倍数を同じ n で暗号化した値が含まれている場合。

## 参考

- https://alpacahack.com/daily/challenges/encrypted-p

## METISの記録

- 期間: 2026-11-26 17:05 JST 〜 2026-11-26 17:14 JST
- 使用アクション数: 1（official_flag_submission_browser ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:14 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,476 | `bd73b3f546b47e0092ef21da5b18cc0716524fa8375c4f1a88e99d1b71b2f6e3` |
| 01-00-encrypted-p.tar.gz | 939 | `3433da18fb766f726f61bc13bc40ecdb58845031c76010ea6e5c4d0b427d737c` |

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
