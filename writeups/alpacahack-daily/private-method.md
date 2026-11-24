# private method

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | private-method |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:43 JST） |
| Flag | `⟦answer:alpacahack-daily/private-method.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | python, eval, name-mangling, jail, misc |
| 問題URL | https://alpacahack.com/daily/challenges/private-method |
| METIS run | `64b2e0736d9f486cb10c0c85962a919e` |

## 概要

eval で Main.{code} を評価する Python サービスで、入力が \w+\(\) に完全一致すればメソッド呼び出しができる。private 扱いの __flag メソッドは定義時に名前マングリングされ _Main__flag になるため、そのマングリング後の名前を呼び出すとフラグが得られる。

## 解析

入力検証は re.fullmatch(r"\w+\(\)") のみで、関数呼び出し形式なら任意のメソッド名を通す。Python の __ 接頭辞メソッドはクラス本体のコンパイル時に _Main__flag へ変換されるため、Main.__flag は AttributeError になるが、文字列 eval は名前マングリングの対象外で、_Main__flag() は通過して呼べる。

## 解法

1. 入力に _Main__flag() を送る。2. サービスは eval("Main._Main__flag()") を実行し、返り値の文字列を表示する。ローカル再現（同一 app.py、ダミーフラグ）で出力 Alpaca{...} を確認済み。実行例: printf '_Main__flag()\n' を stdin に流す。ソルバーは stdin/stdout で送受信しフラグ行を stderr に出力する。

## 使用したスクリプト

- [private-method-solver.py](files/private-meth/private-method-solver.py)

## 学び・再利用できる手法

- 名前マングリングは定義時に適用されるため、private 名は _ClassName__name 形式で呼べる
- 正規表現で呼び出し形式だけを許可しても、任意メソッド名の呼び出しは防げない

- **Python 文字列 eval で名前マングリング後の private メソッドを呼ぶ**（misc）: クラス内の __name は定義時に _Class__name へ変換される。eval される文字列では変換されないため、マングリング後の名前を直接指定すれば private メソッドを呼べる。
  - 適用条件: 入力が eval(f"Obj.{input}") 相当で評価され、呼び出し形式以外の検証が弱いこと。対象クラス名が分かること。
- **正規表現で呼び出し形式のみ許可する検証の限界**（misc）: \w+\(\) のような正規表現は関数呼び出しの形だけを確認し、呼ぶ名前の可視性や存在は確認しない。
  - 適用条件: 許可判定が形式チェックだけで、評価対象の名前空間を制限していないサービス。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:43 JST
- 使用アクション数: 11（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×2, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:43 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,413 | `e24c14a24a41d5b59fea2cc11590731cc10ce1914298725529a5e5e32f118cb7` |
| 01-00-private-method.tar.gz | 730 | `5e75becd0d8e4770c3fedcd6b0b067be61b388da9f3c6ae85263a8bcf652ecbf` |
| .metis-derived/aec3fbd622f445a995388b9d4f94c8b7.bin | 10,240 | `c1d41850cc7dc7d6c69c03866ba441b99abd134d5362f7a1b2cfc2ecd18f5df0` |
| .metis-derived/0ebb8968669044c7b5f1e77ef68883e4.bin | 10,240 | `c1d41850cc7dc7d6c69c03866ba441b99abd134d5362f7a1b2cfc2ecd18f5df0` |
| .metis-derived/c1037baadae7436cb6e068ccafbf4bf4.bin | 270 | `4a7f4795e35852e49ff538151f99c07ef5b4c093ed2b41edd8f2141cd9f1d6b7` |
| .metis-remote/3b7baaae96f846b08e05ce32a45df97b.recv | 62 | `d72d9ee1723d86c622496f46125d589fdf09942a779f1430e0cbc23c6af481bc` |
| .metis-remote/282c1156d3534fa0924ffef264cf95d6.recv | 62 | `d72d9ee1723d86c622496f46125d589fdf09942a779f1430e0cbc23c6af481bc` |

### 接続先

- 34.170.146.252:55037

<sub>METIS writeup — 更新: 2026-11-24 00:43 JST</sub>
