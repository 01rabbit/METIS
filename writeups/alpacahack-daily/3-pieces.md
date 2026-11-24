# ✌️✌️✌️

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | 3-pieces |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:03 JST） |
| Flag | `⟦answer:alpacahack-daily/3-pieces.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | shamir, secret-sharing, lagrange |
| 問題URL | https://alpacahack.com/daily/challenges/3-pieces |
| METIS run | `e18f2c76b1bb46d687ff8021f624f020` |

## 概要

Shamir秘密分散 (threshold 3, mod 2^521-1) で3つのシェアが全て与えられている。ラグランジュ補間で f(0) を計算すると秘密(フラグ)が復元できる。

## 解析

f(x)=c0+c1x+c2x^2 の2次多項式で、3点 (1,2,3) が出力されている。しきい値ちょうどの点数なので未知数3つの連立一次方程式が一意に解け、c0=f(0)が秘密。

## 解法

P=2**521-1 上でラグランジュ基底 L_i(0)=prod_{j!=i}(-x_j)/(x_i-x_j) を計算し、sum y_i*L_i(0) mod P を求めて bytes に変換する。pow(d,-1,P) で逆元を取る。

## 使用したスクリプト

- [3-pieces-solver.py](files/3-pieces/3-pieces-solver.py)

## 学び・再利用できる手法

- - シェア数がしきい値に達していれば Shamir は即解ける
- - f(0) をラグランジュ補間で直接計算する

- **Lagrange interpolation at x=0 for Shamir shares**（crypto）: しきい値以上のシェアから素体上でラグランジュ補間し f(0) を復元する。
  - 適用条件: 素数modの多項式、シェア数>=しきい値、x座標が既知で異なる

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:03 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:03 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 383,909 | `b4fd6a4d0c25608ef11c975850bfe8736bd1ce0cacedd4fc8ca3de1b4ba94a57` |
| 01-00-3-pieces.tar.gz | 834 | `d6f2bc1170cd1f56e430ed54dd110c0fb5ed5970630d06facefc1e764dde5e02` |
| .metis-derived/dd3a12fddc8e4b48bc90d495fc9d0ae4.bin | 10,240 | `05af0bed196032f403e33b9be6a2001cbb76606bb6bdcd2a31c6cbb600b1d392` |

<sub>METIS writeup — 更新: 2026-11-24 12:03 JST</sub>
