# RPS GAME

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | rps-game |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:31 JST） |
| Flag | `⟦answer:alpacahack-daily/rps-game.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, random, markov, game, stable-sort, bayesian |
| 問題URL | https://alpacahack.com/daily/challenges/rps-game |
| METIS run | `a1b5609decf742fdbea29ecf3f0e4486` |

## 概要

1000ラウンドのRPSで毎ラウンド相手の手が安定ソート(乱数キー)で決まる。相手の手の遷移をベイズ推定し、最も確率の高い手に勝つ手を出して600勝を狙う。

## 解析

相手の手は毎回 shuffle（random.getrandbits(1) をキーにした sorted）後の先頭要素。安定ソートなので状態は3要素の並び替え6通りのマルコフ連鎖で、各ラウンドの観測は先頭の手のみ。全状態を仮定したベイズフィルタで次の相手手を予測でき、平均勝率は約62%で閾値60%を超える（単純な乱数予測ではなく遷移の偏りを使う点が要点）。

## 解法

1) 初期状態は [r,p,s]。2) 各ラウンド: 現在の信念から8通りの遷移確率を計算し、次の先頭手の確率が最大の手 x を選ぶ。3) 出す手は x に勝つ手 (idx(x)+1)%3。4) 観測された相手手で信念を条件付けして更新。コード要点: successors(state) = 3ビットキーで sorted 。ローカル模擬では約96%の試行で600勝以上（失敗時は接続し直せば新しいゲーム）。

## 使用したスクリプト

- [rps-game-solver.py](files/rps-game/rps-game-solver.py)

## 学び・再利用できる手法

- 乱数の影響が見えても、観測から遷移の偏りを推定すれば閾値型ゲームに勝てる
- 相手の状態を完全に観測できなくても、有限状態のベイズフィルタで予測精度を上げられる

- **安定ソートによる状態遷移の追跡**（misc）: 乱数キーでの sorted は安定ソートのため、出力先頭の遷移が有限状態の連鎖になる。観測から状態分布を追跡して次の出力を予測する。
  - 適用条件: 乱数で並べ替えられるが並べ替え元が前回の結果であり、状態が小さい有限集合である場合
- **閾値型ゲームでの予測勝率最大化**（misc）: 勝利数が閾値以上でフラグが出るゲームでは、毎ラウンドの予測確率が最大の手を出すことで平均勝率が閾値を上回る。失敗時は接続をやり直す。
  - 適用条件: 各接続が独立したゲームで、必要勝率が予測可能な確率より低い場合

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:31 JST
- 使用アクション数: 14（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, remote_service_solver_pipe ×4, sandboxed_dynamic_execution ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:31 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,309 | `935e5bdb14c4b7ba19916a94061cca670cf427fba4eae63155a1f136aabe1aca` |
| 01-00-rps-game.tar.gz | 895 | `eba43c7d8d805cb3c8db168cb7886f392a8d5955ab5faf7ff2a2b61c59a3b7e8` |
| .metis-derived/6f678a00898745e69733677c4cfa1862.bin | 10,240 | `283520375afc7553f66b49298e0358be9d3406a7afad37266ad7c06585afa051` |
| .metis-derived/3cd4cae615e547f9981ba3bd08e679e7.bin | 818 | `f3bd210854ab31aa1fe6338cab16fe05bc2533a305bb32f681db88e7f9eb719d` |
| .metis-remote/0cbd1ce7a4e946298b001c33a0e25573.recv | 24,498 | `1c87282a8a64f13a4c20b14b68c92b7ea61e0045de65a2d97f1218f5b4b62b62` |
| .metis-remote/8e06497fb0334645ac59bcc262fbe1b5.recv | 23,902 | `5a3f76d61ff14a25ef24a1e7444be7537f5d7a4242afe12f56da0fe65bcc9a37` |
| .metis-remote/dbc7abb196af41f69d9e66e1306aba91.recv | 23,808 | `4676239db466be0b7eeb59f924fe6ba11f936e3f51c917521f9f4e87743ebf51` |
| .metis-remote/6991ab009edf44f19dd7911dcbcf767c.recv | 53,405 | `3e4086a3de41b498c135dae535f2fff24d394fc2547e7e9b6693cd78353f3832` |

### 接続先

- 34.170.146.252:51555

<sub>METIS writeup — 更新: 2026-11-24 12:31 JST</sub>
