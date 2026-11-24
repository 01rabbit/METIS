# True or False

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | true-or-false |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:44 JST） |
| Flag | `⟦answer:alpacahack-daily/true-or-false.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | oracle, ternary-search, python, misc |
| 問題URL | https://alpacahack.com/daily/challenges/true-or-false |
| METIS run | `47674c98149b4d7b9159cf58a0e30dac` |

## 概要

a ∈ [0, 2^44) を当てる問題。eval できる式は数字・a・+-*/()<>= に限られ、出力は True / False / Error の3通りで28回まで使える。3^28 > 2^44 なので、ゼロ除算を Error として使う3分探索で必ず当てられる。

## 解析

eval の結果は bool で表示され、例外は Error と表示される。'/' が使えるので 1/0 で ZeroDivisionError を起こせる。区間 [lo,hi) を m1, m2 で3分割し、`(a<m1)*(1/((a<m1)+(a>=m2)))` を評価すると、a<m1 なら 1.0 (True)、a>=m2 なら 0 (False)、中央なら分母が 0 で Error になる。3^28 ≈ 2.3e13 > 2^44 ≈ 1.76e13 なので28回で区間が1点になる。

## 解法

1. lo=0, hi=2^44 から始め、third=ceil((hi-lo)/3)、m1=lo+third、m2=m1+third とする。
2. 上の式を送り、True なら hi=m1、Error なら [m1,m2)、False なら lo=m2。
3. 28回後の lo を Guess に送る。

```python
r = ask(f"(a<{m1})*(1/((a<{m1})+(a>={m2})))")
```

## 使用したスクリプト

- [true-or-false-solver.py](files/true-or-fals/true-or-false-solver.py)

## 学び・再利用できる手法

- 例外の有無も1つの出力として数えると、真偽の oracle は3値になる
- 問い合わせ回数と情報量（log2(3)×回数）を先に比べると方針が決まる

- **例外を第3の答えにした3値 oracle の3分探索**（misc）: 真偽しか返さない eval oracle でも、例外（ゼロ除算など）が別の表示になるなら3値の oracle として使える。区間の中央3分の1でだけ例外が起きる式を作ると、1回で log2(3) ビット得られ、3分探索で秘密の整数を特定できる。
  - 適用条件: 式を評価して True/False/例外を区別して返すサービスで、問い合わせ回数が2分探索では足りない

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:44 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, read_only_artifact_analysis ×5, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:44 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,117 | `ad01caff1238e9df41054f5ae17acfecfcf2b71b3678faacac1e16391de681e2` |
| 01-00-true-or-false.tar.gz | 938 | `06fb2505cf00733c986a1711d8fa6b2e43ab9e66b9b10e15703d3c1e610ebb66` |
| .metis-derived/ab641a778300436e948b65c2b9d02ec1.bin | 10,240 | `ed29034feb77237e694ec9202db93010a66b8e094d6bced1c3f5063fe04fdc82` |
| .metis-remote/308c3c28efd449c490337ae05426d79d.recv | 429 | `74660ccf65792106d1ea7011704c7519bb42898012318ec6d9337d9b24a8feda` |

### 接続先

- 34.170.146.252:23143

<sub>METIS writeup — 更新: 2026-11-24 00:44 JST</sub>
