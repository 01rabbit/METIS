# The Horn

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | the-horn |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:18 JST） |
| Flag | `⟦answer:alpacahack-daily/the-horn.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | block cipher, affine, permutation, chosen plaintext |
| 問題URL | https://alpacahack.com/daily/challenges/the-horn |
| METIS run | `eb19adedeb434b2984f0cb18fc4e88a4` |

## 概要

鍵XORとバイト置換(PBOX)をR回繰り返すブロック暗号は全体がアフィン写像になる。E(0)で定数項を得て、置換の逆を適用すれば1クエリで任意の暗号文を復号できる。

## 解析

encrypt は各ラウンドで pt^key の後に固定のバイト置換を行う。置換はXORと可換なので E(x)=P^32(x) XOR K' (K'は鍵と置換だけで決まる定数)。E(0)=K' が得られ、P^32 は既知の固定置換。

## 解法

1) pt=00*32 を送り k0=E(0) を得る。2) y=CHALLENGE_ct XOR k0。3) P^32 を range(32) に適用して置換表 m を作り、x[m[i]]=y[i] で逆置換。4) guess で x を送る。ローカルで乱数鍵20回検証済み。

## 使用したスクリプト

- [the-horn-solver.py](files/the-horn/the-horn-solver.py)

## 学び・再利用できる手法

- XORと置換だけの暗号はアフィンで、E(0)一回で定数項が取れる
- 非線形要素(S-box)や鍵加算の混合がないと全ラウンド数が無意味

- **XOR+置換SPN のアフィン性を利用した1クエリ復号**（crypto）: E(x)=L(x) xor c の形なら E(0) で c を取り、L の逆で復号できる。
  - 適用条件: 非線形層が無く、鍵加算とビット/バイト置換のみ。選択平文オラクルがある。

## METISの記録

- 期間: 2026-11-23 19:56 JST 〜 2026-11-23 20:18 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:18 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,886 | `eb68f479cbbd91078492d00cc25178a71e88794c5cac14da3333079ad5eaf41c` |
| 01-00-the_horn.py | 1,019 | `1ca86e0e81f2b209a12a5666f67a8fda6871990931ad816bbb99914b80073508` |
| .metis-remote/2e6587a50ca24657bc8bcc83ec645001.recv | 149 | `0e543d36a54071b830efadb3d254dcd69b5c1f3074997d5eded5a32f051d4e06` |
| .metis-remote/2402ccba0cfc4ffc875b5e5c0b0635c9.recv | 300 | `ce1742197f710080892c566efed1123ee1ead3dd4f58f54cc1b53b2d8f1300cc` |

### 接続先

- 34.170.146.252:37137

<sub>METIS writeup — 更新: 2026-11-23 20:18 JST</sub>
