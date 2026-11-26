# bloom

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | bloom |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:46 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/bloom.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto, xor, otp, statistics |
| 問題URL | https://alpacahack.com/daily/challenges/bloom |
| METIS run | `989f640b95894ae495e01b9ba45af783` |

## 概要

Enter ごとに flag を新しい鍵で XOR して出す使い捨て XOR。鍵バイトは 1〜255 で 0 にならないため、暗号文の各位置には平文と同じ値が絶対に現れない。受信した2492個のサンプルから、各位置で一度も出なかった印字可能文字を拾って flag を復元した。

## 解析

server.py は Enter ごとに secrets.randbelow(255)+1 で鍵バイトを作り、FLAG と XOR した結果を hex で出す。鍵が 0 を取らないので cipher[i] != flag[i] が常に成り立つ。各位置で255通りの値がすべて出そろえば、出なかった1値が flag[i] になる。ただし全値をそろえるにはクーポン収集問題で1位置あたり平均約1560回、全位置では数千回かかる。

## 解法

インスタンスを起動し、bloom_pipe.py を metis remote pipe で動かして Enter を送り続けた。このソルバーは全位置で255値がそろうまで待つ設計だったが、約2250サンプル付近でパイプがタイムアウトし、flag を出す前に終わった。それまでに受信した2492個の暗号文はそろっていたので、そこからオフラインで復元した。flag は印字可能 ASCII なので、各位置で 0x20〜0x7e のうち一度も現れなかった値を数えると、どの位置でもちょうど1つに絞れた。その値を並べたものが flag である。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [solve.py](files/bloom/solve.py)
- [bloom_pipe.py](files/bloom/bloom_pipe.py)

## 学び・再利用できる手法

ワンタイムパッド風でも鍵の分布に欠け（0 を除外）があると、消去法で平文が漏れる。全256値がそろうのを待つ必要はなく、平文の文字種で候補を絞れば必要なサンプル数はずっと少ない。長時間の対話ソルバーは途中経過を保存しておくと、タイムアウトしても無駄にならない。

- **鍵に 0 を含まない XOR を消去法で破る**（crypto）: 鍵バイトが 0 を取らないなら暗号文の各位置に平文と同じ値は出ない。多数のサンプルを集め、各位置で一度も出なかった値を平文とみなす。
  - 適用条件: 同じ平文を毎回新しい鍵で XOR して何度でも出力でき、鍵バイトの分布から特定の値（0 など）が除かれている場合。
- **平文の文字種で消去法の候補を早く絞る**（crypto）: 全値が出そろうのを待たず、平文が取りうる範囲（印字可能 ASCII など）に限って未出現の値を数えると、少ないサンプルで一意に決まる。
  - 適用条件: 消去法型の統計攻撃で、平文の文字集合が既知または推定できる場合。各位置で候補が1つになったかを確かめてから採用する。

## 参考

- https://alpacahack.com/daily/challenges/bloom

## METISの記録

- 期間: 2026-11-26 17:02 JST 〜 2026-11-26 17:46 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:46 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 393,576 | `c1801f98c3de1b4df352e903b2ff923e07f44b5bbf3d3099220ff5901045bc58` |
| 01-00-server.py | 544 | `b29470e959ad2db363a39db09afa75902119a2f9bbf7b0158bdac7a330d3b288` |
| .metis-remote/d6ce11b658e24937aed7978910e90aac.recv | 485,980 | `2a270a333d75846a3a6212ee84f1b6c9af67991ba79c6807759d4a3913355c95` |

### 接続先

- 34.170.146.252:10214

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
