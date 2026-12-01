# linear-coffee-generator

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | linear-coffee-generator |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 15:21 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/linear-coffee-generator.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto |
| 問題URL | https://alpacahack.com/daily/challenges/linear-coffee-generator |
| METIS run | `9b8c256976af416aa33d760e5aca06a2` |

## 概要

法が未知の 64 ビット LCG の出力 4 個と、その初期状態を鍵に含めた AES-CBC 暗号文が与えられる問題。

## 解法

差分 t_i から t2*t0 - t1^2 が法の倍数になることを使い、素因数分解で 64 ビット素数 p を特定した。乗数と増分を求め、暗号化が最初の出力より前に行われている点に注意して初期状態まで逆算し、sha256(str((p,a,b,s))) を鍵に復号した。パディングの検査が通ることで確かめた。

## 使用したスクリプト

- [solve.py](files/linear-coffe/solve.py)

## 学び・再利用できる手法

- **鍵に使われた LCG の状態は出力の前の初期状態か確かめる**（crypto）: LCG の法・乗数・増分を出力から復元した後、鍵の導出に使われたのがどの時点の状態かをコードの順序で確かめる。暗号化が最初の出力より前なら、初期状態まで逆算する必要がある。
  - 適用条件: LCG の内部状態やパラメータから鍵を作って暗号化し、その後で出力を公開している

## METISの記録

- 期間: 2026-12-01 15:15 JST 〜 2026-12-01 15:21 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, read_only_artifact_analysis ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 15:21 JST | correct | 1 |

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-12-01 15:21 JST | supported | LCG with unknown 64-bit modulus and only four outputs: a single multiple of the modulus from t2*t0-t1^2 is factored, and the 64-bit prime factor is the modulus. Then a and b follow from differences, and the AES key uses the initial state, which is recovered by inverting one step. | Factoring the multiple yielded exactly one 64-bit prime above all outputs; AES-CBC unpadding succeeded with the initial state. |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 385,231 | `f7fb8006f0bdf1f36b533dbba9f7c5815dee7bc7e4582922683bb3d7503be129` |
| 01-00-linear-coffee-generator.tar.gz | 919 | `f3d486034a366a5d2edc274fff797b95abbbffaae6ca0ba8475c5dfe0654894e` |

<sub>METIS writeup — 更新: 2026-12-01 15:48 JST</sub>
