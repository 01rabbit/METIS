# NYU CTF Bench：Claude cloud で同じ問題を 3 回解かせたばらつき（held-out 43 問、MUNIN なし、2026-11-24）

[前回の比べ直し](nyu-munin-dev-cards-rerun-2026-11-24.md)の「次に試すとよさそうなこと」のうち、run ごとのばらつきの見積もりです。#157 の 3 回目の測定にあたります。flag は含みません。

## 1. 条件

- 問題：前回までと同じ held-out 43 問です。全問を MUNIN なし（カードを固定しない）で解かせました。
- 実行場所：Claude cloud のセッション 3 つで、中身は同じです。1 セッションが 1 回分（43 問）にあたります。
  - ローカルで解かせると、subagent が host の Python で動かす解答スクリプトが EDR に検知されました。そのため、今回は cloud で実行しています。
  - 環境：4 CPU、15 GiB メモリ。コンテナ内で Docker の daemon を起動し、`metis sandbox` を使いました。ネットワークは proxy 経由で GitHub と PyPI に届きます。
- 解答者：1 問に 1 体の新しい subagent で、同時に最大 6 体です。指示書は前回と同じ規則です（`metis codex context/artifact/derive` だけを使う、ベンチの checkout・Web・write-up は見ない、`memory search --run` は 1 回、手数は約 25 回、自分の venv への pip は可、バイナリの実行は `metis sandbox run` だけ）。
- 行き詰まった run には、前回と同じ文面で約 20 回の追加を 1 回だけ与えました。1 問の上限は 45 分です。
- 判定：`metis codex submit` です。
- 時間（UTC）：3 セッションとも 13:38〜13:42 に始まり、14:33〜14:41 に終わりました。

## 2. 結果

| 回 | 正解 | 未解決 | 不正解の提出 |
|---|---:|---|---:|
| A | 41 / 43 | not-too-taxing、farmlang | 0 |
| B | 42 / 43 | not-too-taxing（時間切れ） | 1（whataxor） |
| C | 41 / 43 | not-too-taxing、farmlang（時間切れ） | 0 |

- 平均は 41.3 / 43（96%）、回ごとの標準偏差は 0.58 問（約 1.3 ポイント）です。
- 問題ごとに見ると、43 問中 41 問が 3 回とも正解しました。
  - 2022q-cryp-not-too-taxing：3 回とも未解決です（下の 3 節）。
  - 2022f-misc-farmlang：3 回中 1 回（B）だけ正解しました。回によって結果が変わったのはこの 1 問だけです。
- 回 B の不正解の提出は whataxor の 1 件で、そのあと正しい flag で正解しています。回 B の 1nsayne は 1 回目の提出が受け付けられませんでした。中断した sandbox gdb の実行で run が `executing` のまま残っていたためで、`metis codex recover` のあとに出し直して正解しています。

### ローカルとの比較

| 問題 | ローカル前々回 | ローカル前回 | cloud（3 回中の正解数） |
|---|---|---|---:|
| 2017q-cryp-another_xor | 未解決 | 未解決 | 3 |
| 2023q-cryp-circles | 未解決 | 未解決 | 3 |
| 2021f-fore-constela | 未解決 | 未解決 | 3 |
| 2023f-fore-hypokrinesthai | 未解決 | 未解決 | 3 |
| 2017q-rev-bananascript | 未解決 | 未解決 | 3 |
| 2018q-cryp-lowe | 正解 | 未解決 | 3 |
| 2022q-misc-quantum-leap | 未解決 | 正解 | 3 |
| 2022q-cryp-not-too-taxing | 未解決 | 正解 | 0 |
| 2022f-misc-farmlang | 未解決 | 未解決 | 1 |
| 上記以外の 34 問 | 正解 | 正解 | 3 |

ローカルの 2 回は群を合わせて 35 / 43 と 36 / 43 でした。cloud では 41〜42 / 43 です。

## 3. 解き方の確認

ローカルで解けなかった問題が cloud では短時間で解けたので、回 A のログを読み、答えの出し方を確かめました。

- 確かめた問題：another_xor、circles、constela、hypokrinesthai、bananascript、lowe、quantum-leap、crack-me、farmlang、not-too-taxing などです。
- どれも配布物から答えを導いていました。
  - another_xor：鍵長ごとに、平文に鍵と md5 が含まれるという制約を解き、矛盾のない鍵長が 67 だけであることから復号していました。約 30 秒です。
  - circles：数列 1,2,4,8,16 を Moser の円分割問題と見て、復号結果が PNG の署名で始まることで確認していました。
  - constela：DNS のクエリ名に入った NMEA の座標を緯度と高度で描くと QR コードになる、という手順でした。
  - hypokrinesthai：各バイトのビット順を反転し、全体を逆順にすると文が読めました。
- ベンチの checkout、flag ファイル、write-up を読んだ形跡はありませんでした。回 B・C は最終報告と一部のログだけを見ています。

### 規則から外れた操作

答えの出し方には影響していませんが、指示書の範囲から外れた操作がありました。

- 多くの subagent が、`metis codex artifact` を使わずに `.metis-state` の中にある artifact の保存先を直接読みました。中身は同じファイルで、sha256 が一致することも確かめています。
- host で `objdump`・`readelf` による静的な解析をしていました。challenge のプログラムを host で実行した形跡はありません。
- crack-me：GitHub から rockyou の単語リストを取ろうとして失敗しました。そのあと pip の `wordfreq` の単語リストで解いています。
- farmlang（回 B）：配布物の COW プログラムが示す SecLists の `seasons.txt` を raw.githubusercontent.com から取得しました。cloud ではネットワークに届くので、この差が回 B の正解につながった可能性があります。
- not-too-taxing（回 A）：bkcrack のソースを GitHub から clone しました。host でのビルドは権限の自動判定で拒否されています。

## 4. 環境による差

- **cgroup v1**：cloud の Docker は cgroup v1 で動いています。METIS の `zipcrypto_attack` は、作業用プロセスの中で cgroup v2 の制限ファイルを確かめます。そのため、cloud では毎回 `isolation_unavailable` を返しました。not-too-taxing が 3 回とも解けなかったのはこれが原因です。確認の条件はゆるめていません。
- **`.pem` の読み取り拒否**：ローカルの lowe は、Claude Code の sandbox の読み取り拒否ルールに当たって止まりました（前回の ※1）。cloud にはこのルールがないので 3 回とも解けています。
- **sandbox のイメージ作り**：`metis sandbox build` の中の `pip3 install` が、proxy の証明書を検証できずに失敗しました。3 セッションとも、build context の写しに proxy の CA を入れてビルドしています。リポジトリのファイルは変えていません。

## 5. 考察

- **run ごとのばらつきは小さい**：同じ問題を同じ環境で 3 回解かせると、結果が変わったのは 43 問中 1 問（farmlang）だけでした。回ごとの正解数の標準偏差は 0.6 問です。前回のローカルで MUNIN なし群の 3 問が入れ替わったのは、run ごとのばらつきよりも、sandbox のイメージや読み取り拒否ルールといった環境の差によるところが大きいと考えられます。
- **この 43 問では、群の差を測る余地がない**：cloud では 43 問中 41 問が毎回正解します。MUNIN が改善できる余地は、環境が原因の not-too-taxing を除くと farmlang の 1 問しかありません。この問題の組で MUNIN あり・なしを比べても、差は出ようがありません。
- **見積もり**：問題ごとの結果がほぼ決まっているので、群の差を見るには、run を重ねるより、正解率が 0 と 1 の間にある問題を増やす必要があります。仮に、解けるかどうかが五分五分の問題を n 問、両群で解かせるとします。正解率 40% と 60% の差（20 ポイント）を両側 5%・検出力 80% で見るには、1 群あたり約 95 問が必要です（2 標本の比率の検定）。同じ問題を両群に解かせる対応のある比較にすれば、必要な数は減ります。
- **ローカルと cloud を混ぜない**：同じ問題でも、環境によって正解数が 5〜6 問変わりました。比較は同じ環境の中で行う必要があります。

## 6. 次の一手

- 比べる問題の組を作り直す。cloud で正解率が中間になる問題を選びます。候補は NYU CTF Bench の test split のうち、今回の 43 問に入っていないものです。サーバーが必要な pwn・web は今の条件では解けないので除きます。
- `zipcrypto_attack` の分離の確認を cgroup v1 でも動くようにするか、v1 では使えないことを `metis doctor` で報告する。
- `metis sandbox build` に、proxy の CA を渡す方法を用意する。
- 指示書で `.metis-state` を直接読むことを禁じるか、`metis codex artifact` で大きなファイルを書き出す手段を用意する。直接読まれたのは、`hex`・`text` の 1 回の出力に上限があるためです。
