# strange filename

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | strange-filename |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:24 JST） |
| Flag | `⟦answer:alpacahack-daily/strange-filename.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | linux, cat, filename |
| 問題URL | https://alpacahack.com/daily/challenges/strange-filename |
| METIS run | `8ec69970cd684b059c4ff2f7090fde26` |

## 概要

Dockerfile の `COPY flag.txt -` でフラグが `-` という名前のファイルとして置かれている。server.py は入力を subprocess.run(['cat', input]) に渡すため、`-` を渡すと cat は標準入力を読んでしまう。`./-` とパスで指定するとファイルとして読める。

## 解析

server.py は ls の結果を表示した後、`$ cat ` に続く入力を1引数として cat に渡す。シェルを通さないのでリダイレクトや展開は使えない。cat（POSIX）は引数 `-` を標準入力の意味に解釈するため、ファイル名が `-` だと直接は読めない。

## 解法

1. 接続すると ls の出力に `-` が見える
2. `$ cat ` に `./-` を送る
3. cat がカレントディレクトリのファイル `-` を読み、フラグが表示される

## 使用したスクリプト

- [strange-filename-solver.py](files/strange-file/strange-filename-solver.py)

## 学び・再利用できる手法

- `-` で始まるファイル名はオプションや標準入力と解釈されるため、`./-` や `--` で区切って指定する

- **ハイフン始まりのファイル名をパス指定で読む**（misc）: `-` や `-x` という名前のファイルは、多くのコマンドで標準入力やオプションと解釈される。`./-` のように相対パスで書くか `--` で引数を区切ると、ファイルとして扱わせられる。
  - 適用条件: 引数1つを渡せるコマンド実行で、対象ファイル名がハイフンで始まる

## METISの記録

- 期間: 2026-11-23 19:56 JST 〜 2026-11-23 20:24 JST
- 使用アクション数: 8（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:24 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,174 | `4a9605532aaf9849c74d2957edc112fd5dec40d6957bcc7ea2e7a8df4008a5a7` |
| 01-00-strange-filename.tar.gz | 651 | `d12076da3609dad6ef6dd34806b55af3072e851742049805c597eb49b4adb7d9` |
| .metis-derived/62010d84e08f4651a8d6e4091584960d.bin | 10,240 | `1cb17e2b2e46f84541ee5e9e4b8868549619b42cf9fd2f27902461a9aada4c12` |
| .metis-remote/1a34bcc9d05849f8ae666356f2bc4e24.recv | 97 | `52766169d461e3c1e12f87283190baf9bd1deef44df5fefc90790315849a8eec` |

### 接続先

- 34.170.146.252:19247

<sub>METIS writeup — 更新: 2026-11-23 20:24 JST</sub>
