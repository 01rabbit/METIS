# Catrunner 2

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | catrunner-2 |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:09 JST） |
| Flag | `⟦answer:alpacahack-daily/catrunner-2.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | python, path-traversal, os.path.abspath, normpath, blocklist-bypass, double-slash |
| 問題URL | https://alpacahack.com/daily/challenges/catrunner-2 |
| METIS run | `d44e1207bf91421386417899c94fa973` |

## 概要

入力パスを os.path.abspath で正規化して cat に渡すサービス。ブロックは正規化後の完全一致 "/flag.txt" と /proc の部分一致だけ。POSIX の normpath は先頭が正確に 2 つの / の場合にそれを保持するため、"//flag.txt" は一致判定を通り、カーネルは / と同じファイルとして解決する。

## 解析

app.py は input() を abspath に通し、isfile が真なら subprocess.run(["cat", path]) する。シェルは介さないのでコマンドインジェクションは無い。問題は拒否判定が正規化後の文字列の完全一致であること。"/./flag.txt" や "/app/../flag.txt" は abspath で "/flag.txt" に潰れて弾かれるが、先頭が // の入力は abspath の結果も // のまま残り、"/flag.txt" との比較をすり抜ける。前作 (Catrunner) の os.path.join 絶対パス回避とは別の仕組みで、正規化関数の仕様差を突く問題。

## 解法

1. プロンプト "$ cat " を待つ。
2. 1 行 "//flag.txt" を送る。
3. 出力の Alpaca{...} 行を抜き出す。
主要コード:
```python
PAYLOAD = "//flag.txt"
sys.stdout.write(PAYLOAD + "\n")
```
ローカル再現 (サンドボックス内) では abspath("//tmp/x/flag.txt") が // を保持し、cat がそのファイルを読めることを確認した。

## 使用したスクリプト

- [catrunner-2-solver.py](files/catrunner-2/catrunner-2-solver.py)

## 学び・再利用できる手法

- 拒否判定は実際にアクセスするパスと同じ正規化後の値で行い、完全一致ではなくディレクトリ基底の包含で判定する
- os.path.abspath は先頭の // を保持する場合があるため、文字列比較の禁止リストは信用しない

- **POSIX normpath の先頭 // 保持による完全一致フィルタのすり抜け**（misc）: abspath/normpath は先頭が正確に 2 つの / の場合にそれを残す。禁止対象の絶対パスを文字列比較で拒否する場合、// を前置した同一ファイルを指定すると比較をすり抜け、カーネルは同じファイルとして開ける。
  - 適用条件: 入力が os.path.abspath 等で正規化された後に完全一致で拒否され、その結果を cat などの外部コマンドや open に渡す。シェルは介さず、実ファイルのパスを指定できる。
- **正規化後の文字列比較による禁止リストの不備を確認する手順**（misc）: "/./x"、"/a/../x"、"//x" を abspath に通して結果を見比べ、正規化の差で比較を外れる表記を探す。
  - 適用条件: パス入力の拒否判定が文字列比較で、正規化関数の出力を比べている場合。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:09 JST
- 使用アクション数: 15（official_flag_submission_browser ×1, read_only_artifact_analysis ×10, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:09 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,696 | `588b77a93bf03d417a65db3d9834d235d07cf36dc4b363328361da8265898813` |
| 01-00-catrunner-2.tar.gz | 781 | `06bf34f5e701e96cf18756b39960cc64b9e7a7c20c6814ca88ed5c418f756466` |
| .metis-derived/2a6460d2f3d64623b9f8278bd33cdd7e.bin | 10,240 | `764ae4f1f97ce529e841a0ea3688fbde0a7718db4c909f58cf1f2451033c702a` |
| .metis-derived/3105fe5560c847b88fe4dff707601193.bin | 289 | `f99a6912a0c4d121cf29a7559f1eb6366127e6e8fa55ab7edb08c43f8b811b7f` |
| .metis-remote/e4453bfdd4b047f88a970671cb05d746.recv | 62 | `24fbb3a6e10a9bba0b016769ce8b15702108a142ed9fd48cf519cc1e3d497e92` |

### 接続先

- 34.170.146.252:32973

<sub>METIS writeup — 更新: 2026-11-24 12:09 JST</sub>
