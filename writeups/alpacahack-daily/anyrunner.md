# Anyrunner

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | anyrunner |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:44 JST） |
| Flag | `⟦answer:alpacahack-daily/anyrunner.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | distroless, java, command-exec, misc |
| 問題URL | https://alpacahack.com/daily/challenges/anyrunner |
| METIS run | `319aec0ff63e4cc8b387bde37d7d6a09` |

## 概要

任意のコマンドを1行受け取り、空白で分割してシェルを通さずに実行するサービス。実行環境は distroless の Java イメージで cat などがない。java ランチャーの @argfile 展開を使い、`/usr/bin/java @/flag.txt` で flag をクラス名として読ませ、エラーメッセージに出させた。

## 解析

Server.java は ProcessBuilder(line.strip().split("\\s+")) でコマンドを起動し、標準エラーもまとめて返す。gcr.io/distroless/java の非 debug 版にはシェルも coreutils もないが、java 自体は使える。java ランチャーは `@file` 引数をファイルの中身（空白区切りの引数列）に展開する。flag は1語なので、最初の非オプション引数としてメインクラス名に解釈され、`Could not find or load main class <flag>` と表示される。

## 解法

接続して `$ ` のあとに `/usr/bin/java @/flag.txt` を送る。応答の `Could not find or load main class Alpaca{...}` から flag を読む。

## 使用したスクリプト

- [anyrunner-solver.py](files/anyrunner/anyrunner-solver.py)

## 学び・再利用できる手法

- distroless でも実行時に必要なバイナリ（java など）自体がファイル読み出しの道具になる
- ランチャーの @argfile 展開や、エラーメッセージへの引数のエコーで中身を表示させられる

- **java ランチャーの @argfile でファイルの中身をエラーに出させる**（misc）: シェルも cat もない環境で java だけを実行できるとき、`java @/path/to/file` とすると、ランチャーがファイルを引数列として展開する。1語のファイルなら、それがメインクラス名として扱われ、クラスが見つからないというエラーメッセージに中身がそのまま表示される。
  - 適用条件: 任意のコマンドを引数付きで実行でき（シェルなし）、java が使える。読みたいファイルの中身が空白を含まない短い文字列

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:44 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×7, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:44 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,957 | `2a66c5753db69a94e728978409f27f8e5439a5f7b1f7746426b53b5ae720e045` |
| 01-00-anyrunner.tar.gz | 1,094 | `28d514f5d8cc49b3001a423d6018e53e085ebf73d94284f89f125607bd2ad9a3` |
| .metis-derived/8ee2e8278dd641b0ac0078df09c75a07.bin | 10,240 | `488a343536e6541b36c1dcbf15bc0530697490855ac99e6b6e2fe5e5ac54a1fb` |
| .metis-remote/24b039ca258847ef8018ca4242a3cb62.recv | 140 | `f4d0a34c4ba4ae6691cb91fcea42c29fabb85d20f409a4ce9e602b2d0336cd10` |

### 接続先

- 34.170.146.252:57222

<sub>METIS writeup — 更新: 2026-11-24 00:44 JST</sub>
