# high-and-low

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | high-and-low |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:33 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/high-and-low.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto, prng, mersenne-twister, state-recovery |
| 問題URL | https://alpacahack.com/daily/challenges/high-and-low |
| METIS run | `9cdf7db166fa415eab7814cd75a9ebfa` |

## 概要

ひねり行列を抜いた Mersenne Twister 風の乱数で、出力の調整は rotr 11 と 0xDEADBEEF の XOR だけなので一手で逆変換できる。312ラウンドで624語の状態を復元し、以後の high/low をすべて当てて所持金を増やし flag を得た。

## 解析

RNG は x = (state[p]&UPPER | state[p+1]&LOWER) ^ state[p+397] で、ひねり行列がない。state[p] = x とし、出力は y = rotr32(x, 11) ^ 0xDEADBEEF なので x = rotl32(y ^ 0xDEADBEEF, 11) で戻せる。各ラウンドで value と next の2つが表示されるため、312ラウンド（624出力）で全状態語が観測済みの x に置き換わり、p=0 の状態がそろう。所持金は624から始まり、最初の312ラウンドは当て推量でも±1のランダムウォークなので破産しない。その後は value < next なら h、それ以外は l と答えればよく、約714回勝てば1337を超える。600秒のアラームは入力をまとめて送れば問題にならない。

## 解法

ワーカーの solve.py は metis sandbox で配布 server.py に対して成功を確かめていた。本番ではインスタンスを起動して接続先を許可し、同じ処理をパイプ用にした hl_pipe.py を metis remote pipe で動かした。312回 h を送って624個の出力を読み、逆変換して状態を作り、予測した選択をまとめて送ると rich man! の表示に続いて flag が出た。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [solve.py](files/high-and-low/solve.py)
- [hl_pipe.py](files/high-and-low/hl_pipe.py)

## 学び・再利用できる手法

出力の調整が回転と定数 XOR だけなら一手で逆変換できる。1ラウンドで2出力が見えるなら、状態の復元に必要なラウンド数は半分になる。時間制限がある対話は入力をまとめて送る。

- **回転と定数 XOR だけの出力調整を逆変換して PRNG の状態を復元する**（crypto）: y = rotr(x, k) ^ C なら x = rotl(y ^ C, k)。状態語数ぶんの出力を集めれば内部状態がそろい、以後の出力をすべて予測できる。
  - 適用条件: Mersenne Twister などを改変した独自 PRNG で、出力の調整が可逆な単純変換で、状態語数ぶんの出力を観測できる場合。

## 参考

- https://alpacahack.com/daily/challenges/high-and-low

## METISの記録

- 期間: 2026-11-26 17:07 JST 〜 2026-11-26 17:33 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:33 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 396,227 | `a68a516b7416df01da5184c9a805602bcd6bc18e8b7ab023c0ab309c2a5651f0` |
| 01-00-server.py | 1,223 | `3f88abd8196e9b6d96ddd4e6f00c4235bc63ff682b3a852f34b7aee702cc4190` |
| .metis-remote/5bf4e649bacc40299e0fc19ec76d5840.recv | 72,877 | `1d922bd213a64d8951a1e364ee35abc63f06654ae2a22a432ec6e42c5441b1fe` |

### 接続先

- 34.170.146.252:12482

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
