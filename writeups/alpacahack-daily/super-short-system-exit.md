# Super Short System Exit

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | super-short-system-exit |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:13 JST） |
| Flag | `⟦answer:alpacahack-daily/super-short-system-exit.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | python, eval-jail, unicode-normalization, NFKC, SystemExit, length-limit |
| 問題URL | https://alpacahack.com/daily/challenges/super-short-system-exit |
| METIS run | `87c4a07bfd4849978ceb7b8989816dab` |

## 概要

eval(input()[:5]) の入力を5文字に制限した Python jail。SystemExit を捕まえた時だけ flag を表示するため、5文字で exit() 相当を実行する必要がある。ASCII の exit() は6文字で収まらないが、識別子の NFKC 正規化を利用すると5文字（識別子3文字＋括弧2文字）で exit() を呼べる。

## 解析

server は入力行の先頭5文字だけを eval し、SystemExit の捕捉時に flag を出力する。exit は4文字＋呼び出しの括弧2文字で6文字となり不足する。Python は識別子を NFKC で正規化してから名前解決するため、互換文字（修飾文字や局所的な別表記）が ASCII の exit に変換される。3文字の互換文字で exit を組み立てれば、5文字の式が exit() と同じ名前解決になる。

## 解法

1. 文字数制限は code points で数えられるので、NFKC で exit に正規化される互換文字3つを選ぶ（例: 修飾 e、ローマ数字の小文字 xi、修飾 t）。
2. 末尾に () を付けて5文字の式にする。
3. eval で SystemExit が上がり、except 節で flag が出力される。

核となるコード: eval("<3文字の互換識別子>()")  （NFKC で exit() になる）
接続先には入力行としてこの5文字を送り、出力中の Alpaca{...} 行を取る。

## 使用したスクリプト

- [super-short-system-exit-solver.py](files/super-short-/super-short-system-exit-solver.py)

## 学び・再利用できる手法

- eval の入力長制限は文字数（code point）単位。バイト数ではない
- Python の識別子は NFKC 正規化されるため、見た目が異なる文字で組み立てた名前が組み込み関数に解決されることがある

- **識別子の NFKC 正規化で文字数制限下の組み込み関数名を作る**（misc）: 文字数制限の eval 入力でも、NFKC で ASCII 名に変換される互換文字を使えば、短い式で組み込み関数（exit など）を呼べる。
  - 適用条件: eval/exec で識別子が解釈され、入力長が code point 単位で制限されている。組み込み名へ正規化される互換文字の組み合わせが存在する。
- **except SystemExit で成功出力する jail の捕捉条件を満たす**（misc）: SystemExit を except で捕まえて flag を表示する実装では、exit() 相当を評価できれば flag が出る。
  - 適用条件: eval 結果や例外の種類で分岐し、SystemExit 捕捉時だけ出力する。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:13 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:13 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,093 | `9ce0e5aa5d48ff79bbe2af1360db0f7f9c4b189f3a31089a54914f966e93cbaa` |
| 01-00-super-short-system-exit.tar.gz | 508 | `4ded6e0d20e63798a371e911c394d7106a5c2894c87ed51266fa842db3eb63c5` |
| .metis-derived/eb66948964344ce7976e3ec0385acaf6.bin | 10,240 | `0f2ea66d80e4bbcdf73c01efb09e9b2873e000d9cef58da603bd57a760abac0b` |
| .metis-remote/c1674d474f8645d6a552521fc41ec5be.recv | 23 | `886e2d502367a3906a93849e1fb6f7ee0ce6dc38f5b0506cd29d6352ff1f9d69` |
| .metis-remote/16d7bf9d9d36405d975cff225679d609.recv | 23 | `886e2d502367a3906a93849e1fb6f7ee0ce6dc38f5b0506cd29d6352ff1f9d69` |

### 接続先

- 34.170.146.252:56916

<sub>METIS writeup — 更新: 2026-11-24 12:13 JST</sub>
