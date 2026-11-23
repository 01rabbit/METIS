# Super Short Python Golf

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | super-short-python-golf |
| カテゴリ | misc |
| 配点 | 4.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:51 JST） |
| Flag | `⟦answer:alpacahack-daily/super-short-python-golf.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | python, pyjail, pydoc, help, length-limit |
| 問題URL | https://alpacahack.com/daily/challenges/super-short-python-golf |
| METIS run | `c8e27c413c5848b09070dd17e1a9e394` |

## 概要

入力は ASCII 6 文字以内に制限され、そのまま eval される。flag はモジュールのグローバル変数 ALPACA_FLAG にある。6 文字の `help()` で pydoc の対話ヘルプを起動し、続けて `__main__` を入力すると、モジュールの DATA 節として ALPACA_FLAG の値が表示される。

## 解析

jail.py は `len(code) <= 6` と ASCII のみを検査して `eval(code)` する。6 文字では print(ALPACA_FLAG) は書けない。しかし `help()` はちょうど 6 文字で、起動した pydoc の対話モードは同じ stdin から長さ制限なしで行を読む。`__main__` を指定すると実行中モジュールのドキュメントが出力され、DATA 節にグローバル変数とその値が並ぶ。

## 解法

1. 3 行をまとめて送る。
```python
PAYLOAD = b"help()\n__main__\nquit\n"
```
2. 応答から `ALPACA_FLAG = '...'` 行を正規表現で抜き出す。pydoc は長い値を省略することがあるので、生の行も確認する。

## 使用したスクリプト

- [super-short-python-golf-solver.py](files/super-short-/super-short-python-golf-solver.py)

## 学び・再利用できる手法

- `help()` は短い eval からの脱出口になる。pydoc の対話モードは追加入力を制限なしで受け付ける。
- `help('__main__')` 相当でモジュールのグローバル変数の値が表示される。

- **help() の対話モードで短い eval 制限を抜ける**（misc）: 文字数制限の厳しい Python eval では `help()` (6 文字) で pydoc の対話ヘルプを起動する。以降の入力は jail の制限を受けない。モジュール名 `__main__` を入力すると DATA 節にグローバル変数の値が表示され、秘密値を読める。
  - 適用条件: eval の入力長がおよそ 6 文字以上許され、help が builtins から消されておらず、stdin/stdout が利用者に繋がっていること。秘密がモジュールのグローバル変数にあること。

## METISの記録

- 期間: 2026-11-23 09:20 JST 〜 2026-11-23 09:51 JST
- 使用アクション数: 12（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:51 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,751 | `9df4485525cd6f6a0abd572b7e8dbdd8ff79d15002dc20e8033a0f6e6a2b75e8` |
| 01-00-super-short-python-golf.tar.gz | 758 | `207c197dcfd92f11ef1ca453eeb88c648d71b6b16d743980f925c175c8b1c645` |
| .metis-derived/a63956bbfdc94e6e8f55733c76bb1d7c.bin | 10,240 | `cea6c4d1613ce7a0744a42c8fd31c27689a94a77b38078a494ee1ce7d2870da5` |
| .metis-derived/38fc01f7085f4808bdb00acaa310140f.bin | 211 | `6e1d14e8d8576ba2fd10b81948cfc8ab2d28addadebd40f5663fa8d7929e503e` |
| .metis-remote/725cac38104b424c8f685c430a493161.recv | 1,278 | `9e788c110dc1a5dae06ecd5ce654c0dfd0d6c18e205dec816a0099e6bff3a926` |

### 接続先

- 34.170.146.252:25764

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
