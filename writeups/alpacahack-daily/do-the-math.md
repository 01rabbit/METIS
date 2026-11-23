# do the math

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | do-the-math |
| カテゴリ | misc |
| 配点 | 5.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:33 JST） |
| Flag | `⟦answer:alpacahack-daily/do-the-math.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | bash, arithmetic-injection, command-substitution, socat |
| 問題URL | https://alpacahack.com/daily/challenges/do-the-math |
| METIS run | `e99ad86f8c274feb9981bcbd716e0475` |

## 概要

bash の数当てスクリプトで、入力値が `[[ "$GUESS" -eq "$SECRET" ]]` の算術比較に渡される。bash の算術評価は配列添字内のコマンド置換を実行するため、`a[$(cat /flag.txt >&2)]` を入力すると任意コマンドが実行され、/flag.txt の内容が stderr 経由でソケットに出力される。

## 解析

chall.sh は `SECRET=$((RANDOM % 1000))` を作り、`read -r GUESS` で入力を受けて `[[ "$GUESS" -eq "$SECRET" ]]` で比較する。`[[ ]]` の `-eq` は両辺を算術式として評価し、変数展開後の文字列 `a[...]` は配列参照として解釈され、添字中の `$(...)` が実行される。クォートしていても防げない。socat は `exec:/app/chall.sh,stderr` で stderr もソケットに流し、/flag.txt は chmod 444 で nobody から読める。

## 解法

1. 配布物の chall.sh / Dockerfile を読み、算術比較と flag の位置 (/flag.txt) を確認する。
2. プロンプトの後に次の payload を 1 行送る。
```python
PAYLOAD = "a[$(cat /flag.txt >&2)]"
sys.stdout.write(PAYLOAD + "\n")
```
3. コマンド置換の出力が stderr (= ソケット) に出るので、応答から flag を読む。比較結果は Wrong でもよい。

## 使用したスクリプト

- [do-the-math-solver.py](files/do-the-math/do-the-math-solver.py)

## 学び・再利用できる手法

- bash の `[[ x -eq y ]]`、`$(( ))`、`let` などの算術文脈に外部入力を渡すと、配列添字経由でコマンド実行になる。
- 出力先が見えない場合は `>&2` などで socat が転送する fd に流す。

- **bash 算術評価の配列添字経由コマンド実行**（misc）: bash の算術文脈 ([[ -eq ]]、$(( ))、let、declare -i) は変数の値を算術式として再評価する。`a[$(cmd)]` を渡すと添字評価でコマンド置換が実行される。出力は stderr など、ソケットに繋がった fd に向ける。
  - 適用条件: 攻撃者の入力が bash の算術比較・算術展開に入り、数値検証がないこと。bash (dash ではない) で動いていること。

## METISの記録

- 期間: 2026-11-23 09:19 JST 〜 2026-11-23 09:33 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, read_only_artifact_analysis ×5, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:33 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,031 | `fca6090f06f6f312d34a9aadf343fea479a57c781d51d0f1beb487f962fdcb57` |
| 01-00-do-the-math.tar.gz | 791 | `6ff8f913653e785f1e48e6abe972efd88b5c96efbafc5c55f2ddc8c9440f0db8` |
| .metis-derived/4e272aa2236f411d9c64b28aed2ead17.bin | 10,240 | `bb498acb6feb6d6c87f70e9b80efe65cf4d4999caf771221365d668823228773` |
| .metis-remote/fb8b6332cc9949a5afb189b115f3bc60.recv | 78 | `0042a270a5c220da7c6110b4953bd16363a30b66bce06e4f8c445e9f304c63ff` |

### 接続先

- 34.170.146.252:31141

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
