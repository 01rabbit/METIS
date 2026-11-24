# xorshift521

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | xorshift521 |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:04 JST） |
| Flag | `⟦answer:alpacahack-daily/xorshift521.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | RNG, xorshift, GF(2), linear-algebra |
| 問題URL | https://alpacahack.com/daily/challenges/xorshift521 |
| METIS run | `30f1805cc8ae4bd28ee6d866412beb2c` |

## 概要

521bit xorshift の状態遷移は GF(2) 上の線形写像。2^521-1 がメルセンヌ素数なので行列の位数が 2^521-1 の約数となり、巨大な反復回数を mod して行列累乗で状態を求め、keystream と XOR してフラグを復元した。

## 解析

next は shift と XOR のみで GF(2)^521 の線形変換 T。反復回数 (521^521)^521 は巨大だが、T^(2^521-1)=I を確認でき(2^521-1 は素数)、指数を 2^521-1 で割った余りに縮約できる。

## 解法

1) T を 521x521 の列ベクトル(整数)で構築。2) assert T^(2^521-1)==I。3) N=pow(521,521*521,2^521-1)。4) 二乗法で T^N を求め state=521 に適用。5) 以降は state&0xFF を expected と XOR しつつ next を進める。

## 使用したスクリプト

- [xorshift521-solver.py](files/xorshift521/xorshift521-solver.py)

## 学び・再利用できる手法

- 線形 RNG は行列累乗と位数による指数縮約で任意ステップ先へ飛べる
- 2^n-1 が素数なら位数検証が簡単

- **GF(2) 行列累乗で xorshift を超長ステップ進める**（crypto）: shift/XOR のみの RNG は GF(2) 線形写像なので、行列化して位数で指数を縮約し二乗法で累乗する。
  - 適用条件: 遷移関数が線形で、状態ビット数程度の行列が扱え、周期(位数)の約数が分かる/検証できる

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:04 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, read_only_artifact_analysis ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:04 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 389,704 | `0b46aaab1b7a6d07bcea6958e746b5a134c2b7d51a415fff03bb0f83939c9330` |
| 01-00-chal.py | 743 | `890f24bb5605638da0fc193760e8c0f672700c68a016356129e350a988a97ebf` |

<sub>METIS writeup — 更新: 2026-11-24 12:04 JST</sub>
