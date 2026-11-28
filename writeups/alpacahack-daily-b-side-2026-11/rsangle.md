# RSAngle

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily B-SIDE 2026-11 |
| 問題番号 | rsangle |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 00:48 JST） |
| Flag | `⟦answer:alpacahack-daily-b-side-2026-11/rsangle.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto, rsa, gaussian-integers, cayley |
| 問題URL | https://alpacahack.com/daily-bside/challenges/rsangle |
| METIS run | `a717a8ed0691489a868110c378639543` |

## 概要

Z/nZ[i] 上で z=(1+im)/(1-im) を e 乗した値が渡される RSA 変種。n が 192 ビットと小さく素因数分解でき、各素数でノルム 1 部分群の位数 p+1 または q-1 を使って e 乗根を取り、CRT で m を復元した。

## 解析

z のノルムは 1 なので、z は (F_p[i])* のノルム 1 部分群に入る。p≡3 mod 4 では F_p[i] は体 F_{p^2} になり、その位数は p+1。q≡1 mod 4 では F_q×F_q に分解し、位数は q-1。e はどちらとも互いに素だった。

## 解法

sage の factor(n) で 96 ビット素数 2 つに分解する。各素数で d=e^{-1} mod (p+1) あるいは mod (q-1) を取り z=c^d を求め、m=(z-1)/(i(z+1)) で戻す。虚部が 0 になることを確認して CRT で結合し、バイト列にするとフラグが出る。復元した m から z^e を計算し直し、配布の c と一致することを確かめてから提出した。

## 使用したスクリプト

- [solve.py](files/rsangle/solve.py)

## 学び・再利用できる手法

- 二次拡大環の上の RSA では、群の位数が p-1 か p+1 かを p mod 4 で見分ける。
- 候補は再暗号化して出力と照合してから出す。

- **Z/nZ[i] 上の RSA で位数 p±1 を使った復号**（crypto）: Z/nZ[i] で暗号化する RSA 変種では、素因数ごとに p≡3 mod 4 なら位数 p+1 系、p≡1 mod 4 なら p-1 系で e の逆元を取り、CRT で戻す。ノルム 1 の元ならそれぞれ p+1・p-1 の部分群に入る。
  - 適用条件: n を素因数分解できること（小さい n など）と、e が対応する群位数と互いに素であること。

## METISの記録

- 期間: 2026-11-29 00:42 JST 〜 2026-11-29 00:48 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 00:48 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 362,974 | `47a32aaaeb20725b58ce8e0e89d223d261baf077a019576908efbb4fb173b8cf` |
| 01-00-rsangle.tar.gz | 592 | `4b1ece8c36ad64d5a3090c7074332858bbab02f33d0bb6479f35bc04160ed131` |

<sub>METIS writeup — 更新: 2026-11-29 00:55 JST</sub>
