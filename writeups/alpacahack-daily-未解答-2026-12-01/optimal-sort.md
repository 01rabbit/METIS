# optimal-sort

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | optimal-sort |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 15:35 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/optimal-sort.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc |
| 問題URL | https://alpacahack.com/daily/challenges/optimal-sort |
| METIS run | `2ab8fb2f3b5b41af91eda4927fccdca3` |

## 概要

n+5 回の xor-swap でランダムな配列（10〜2000 要素）を整列させる問題。

## 解法

Python の負の添字で i と i-n が同じ要素を指すため、xor-swap が x^=x となって要素が 0 になる。全要素を 0 にすれば整列とみなされる。往復ごとに待つと 2000 要素の回で時間切れになったので、未処理の後ろ 8 要素が残るまでは操作をまとめて送り、最後の 8 個だけ 1 回ずつ整列判定を確かめた。

## 使用したスクリプト

- [solve.py](files/optimal-sort/solve.py)

## 学び・再利用できる手法

- **負の添字で同じ要素を指すと xor-swap は要素を 0 にする**（misc）: xor-swap は i と j が同じ記憶位置だと値を 0 にする。i != j の検査だけなら、負の添字 i-n で同じ要素を指定してすり抜けられる。
  - 適用条件: Python のリストに対し、添字の範囲を検査せずに xor-swap を行う
- **往復の多い遠隔操作は送信をまとめて時間を節約する**（misc）: 1 操作ごとに応答を待つと往復時間が積み重なる。結果が途中で変わり得ない区間は入力をまとめて送り、変わり得る終盤だけ 1 回ずつ確かめる。
  - 適用条件: 数千回の対話が必要で、途中で終了条件が満たされる可能性が低いことを計算できる

## METISの記録

- 期間: 2026-12-01 15:15 JST 〜 2026-12-01 15:35 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×2, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 15:35 JST | correct | 1 |

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-12-01 15:22 JST | supported | optimal-sort: swap(i, i-n) aliases the same element under negative indexing; xor-swap then zeroes it. Zeroing positions 0..n-1 sorts the list with n ops per round (limit n+5). | app.py: xor swap, limit=len+5 per round, sorted check after each op. Sandbox run with real app.py and fake flag: all four rounds passed, flag printed, 0.088s elapsed. |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,252 | `c117061cf1df1bf43ad6b2653fd55b1d02b2169750b970eeca0d56a2cb5ef654` |
| 01-00-optimal-sort.tar.gz | 887 | `286af6203a7757e11f205ad6238ad6c2fb6c910a2b73fa7c20c2a9439fc2b667` |
| .metis-added/app.py | 874 | `393a3b1092c0d7a83d8b29e06aae9f83546eaccc68245b8e46b603f9d81d7625` |
| .metis-added/solve.py | 1,855 | `47224409d1f56516bb9c94d4254062b9e1ead98a5c6ebf8c6d352289e5751994` |
| .metis-added/driver.py | 593 | `811617a1ceefef74a2941cf9ced2952f25d8f1e90175b9b1ad99fce1c9254b78` |
| .metis-remote/95e18b7b60ac49d1b2d1ff1488c90446.recv | 169,420 | `8913ba10502d3d1fe6440e5920c700c29f8bdf1a4eb7d0fe9e75578128f03008` |
| .metis-remote/6556abbc12904393bd79528d0082b2a6.recv | 269,853 | `7d9422427b4651e9cfb92115fbe5d7ae73eea269010a75d7575dfa67fbfc6d6d` |

### 接続先

- 34.170.146.252:53656

<sub>METIS writeup — 更新: 2026-12-01 15:48 JST</sub>
