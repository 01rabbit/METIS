# Catrunner

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | catrunner |
| カテゴリ | misc |
| 配点 | 2 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:35 JST） |
| Flag | `⟦answer:alpacahack-daily/catrunner.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | python, path-traversal, os.path.join, absolute-path |
| 問題URL | https://alpacahack.com/daily/challenges/catrunner |
| METIS run | `e94f4fb61d2043beaeda48bb43f8ff39` |

## 概要

入力したファイル名を `os.path.join("/app", filename)` で連結して `cat` するサービス。フィルタは `..` を含まないことだけ。os.path.join は第 2 引数が絶対パスだと前の要素を捨てるので、`/flag.txt` を入力するとルートの flag を読める。

## 解析

jail.py は `assert ".." not in filename`、`path = os.path.join("/app", filename)` を行い、`os.path.isfile(path)` が真なら `os.system(f"cat {path}")` を実行する。os.path.join の仕様で、絶対パス要素が来るとそれ以前の要素は破棄される。Dockerfile は flag.txt を / にコピーしているので、`/flag.txt` で十分。

## 解法

1. `$ cat /app/` プロンプトを待ち、`/flag.txt` を送る。
```python
PAYLOAD = "/flag.txt"
sys.stdout.write(PAYLOAD + "\n")
```
2. 出力から `Alpaca{...}` を抜き出す。

## 使用したスクリプト

- [catrunner-solver.py](files/catrunner/catrunner-solver.py)

## 学び・再利用できる手法

- os.path.join(base, user) は user が絶対パスだと base を無視する。`..` だけを禁止してもパストラバーサルは防げない。
- 根本対策は realpath 後に base 配下かを検査すること。

- **os.path.join の絶対パスによる基底ディレクトリ無効化**（misc）: Python の os.path.join(base, x) は x が絶対パスなら base を破棄する。`..` のみを禁止するフィルタは絶対パス入力で回避でき、任意の絶対パスのファイルにアクセスできる。
  - 適用条件: ユーザー入力が os.path.join の 2 番目以降の引数にそのまま入り、絶対パスの検査や realpath による基底チェックがないこと。

## METISの記録

- 期間: 2026-11-23 09:21 JST 〜 2026-11-23 09:35 JST
- 使用アクション数: 11（official_flag_submission_browser ×1, read_only_artifact_analysis ×8, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:35 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 389,815 | `cab556a537d13432eaeb4141c71bfd6850118f4307c5a5068bc3f39da2e76f66` |
| 01-00-catrunner.tar.gz | 712 | `b9c410a4d2ac24eb90644e272813e4737b5a7c3c5ba138ae2436e09c550e471e` |
| .metis-derived/eb7b9785bd074beaa300091791cd8cb3.bin | 10,240 | `b677ab1175d72f8c65659ff23e5bc3393287899aeca98f64ca159fd1c3f5e0a0` |
| .metis-derived/553752a85bb94e7fa864455a27861afb.bin | 250 | `348f484918afd1852e587672b627a2e1e11d6d88df48549033bef9c4f4d87815` |
| .metis-remote/0fbd73c6057b4dd19c8a6258ea2aa4b8.recv | 67 | `d4bb6b144650140db5c79b6709937bc0ed00eb0a9ae2042d063b7a339d6de965` |

### 接続先

- 34.170.146.252:22771

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
