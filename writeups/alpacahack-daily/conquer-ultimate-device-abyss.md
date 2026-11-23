# Conquer Ultimate Device Abyss

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | conquer-ultimate-device-abyss |
| カテゴリ | rev |
| 配点 | 6.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:29 JST） |
| Flag | `⟦answer:alpacahack-daily/conquer-ultimate-device-abyss.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rev, cuda, gemm, linear-algebra, matrix-inverse |
| 問題URL | https://alpacahack.com/daily/challenges/conquer-ultimate-device-abyss |
| METIS run | `762e6871620f43248693be4c1cc9507c` |

## 概要

CUDA カーネル (chal.cu) が 64 バイト入力を 4x4 int32 行列 A として読み、e = 12*(A·B) + 29*C0 を目標行列 flag と比較する rev 問題。A = ((flag - 29*C0)/12)·B^{-1} を Fraction で厳密に解き、全要素が整数になることを確認してリトルエンディアン int32 に詰めて flag を得た。

## 解析

配布物に chal.cu があり、GEMM 形式の計算 `12*(A·B) + 29*C0` (B, C0 は定数) を行う。A は入力 64 バイトを int32 x16 と解釈したもの。線形なので逆行列で解ける。入力長チェックは strlen==0x41 (64 文字+改行) で整合する。

## 解法

X = (F - 29*C0)/12 を Fraction で計算し、A·B = X を B^T A^T = X^T として Gauss-Jordan で解く。
```python
X=[[Fr(F[i][j]-29*c[j],12) for j in range(4)] for i in range(4)]
# Gauss-Jordan on B^T | X^T
for row in A:
    for v in row:
        assert v.denominator==1
        out+=struct.pack('<i',int(v))
```
全要素が整数になったことを正当性の確認とした。

## 使用したスクリプト

- [conquer-ultimate-device-abyss-solver.py](files/conquer-ulti/conquer-ultimate-device-abyss-solver.py)

## 学び・再利用できる手法

- GPU カーネルでも検査が線形代数 (GEMM) なら、ホスト側で有理数演算により厳密に逆算できる。
- 解の全要素が整数になるかは良い健全性チェックになる。

- **線形な行列演算によるフラグ検査を有理数の逆行列で厳密に解く**（rev）: 検査が 入力行列 A に対する a*(A·B) + b*C == 目標 の形なら、(目標 - b*C)/a を求めて B の逆行列を掛ければ A が得られる。浮動小数ではなく Fraction で Gauss-Jordan を行い、解が整数であることを確認してから元のバイト表現 (int32 LE 等) に戻す。
  - 適用条件: 検査処理が線形 (行列積・加算・定数倍) で、定数行列が正則。ソースまたは定数が抽出できる。

## METISの記録

- 期間: 2026-11-23 09:21 JST 〜 2026-11-23 09:29 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:29 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 383,891 | `2bda0c44c52250baf48544dff2a549d320b3f4aea23e2d6e0104ac526f53ed01` |
| 01-00-conquer-ultimate-device-abyss.tar.gz | 642,583 | `6cd94f2c117faf3e09f107f1d1bd6afb1323cf29b3fa2933996ada82dd45bf33` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
