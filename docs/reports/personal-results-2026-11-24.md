# 実サイトでの個人解答結果（2026-11-24 時点）

#8（自分に合う METIS 設定の選定）と #6（single と multi-agent の比較）に使う実データです。
`metis contest results` で contest board・run のイベント記録・公式ブラウザ判定・write-up を結合し、
1問1行で書き出しました。元データは同じディレクトリの `personal-results-2026-11-24.json` です。
flag、答えの digest、提出候補、write-up の本文は含みません。

## 集計

| サイト | 問題数 | 公式に正解 | 記録上の一発正解 | 所要時間の中央値（分） |
|---|---:|---:|---:|---:|
| AlpacaHack Daily | 126 | 126 | 126 | 24.6 |
| AlpacaHack B-SIDE | 1 | 1 | 1 | 21.3 |
| ksnctf | 41 | 28 | 27 | 11.8 |

AlpacaHack Daily の難易度別（サイトの表示による）：

| 難易度 | 問題数 | 所要時間の中央値（分） |
|---|---:|---:|
| Welcome | 6 | 3.4 |
| Easy | 27 | 14.4 |
| Medium | 52 | 29.3 |
| Hard | 41 | 25.2 |

AlpacaHack Daily のカテゴリ別：crypto 30問（中央値 9.4分）、rev 12問（8.1分）、misc 45問（28.1分）、
pwn 13問（28.1分）、web 26問（42.2分）。web は admin bot を使う問題で、外部の受信先の確認を待った時間を含みます。

## ユーザーにしか用意できない前提（#165 の検出）

- 外部の受信先：Greetings CGI、Small Image Uploader 2、Xwitter
- libc の正確な版（信頼度 low）：no win func、integer division、pacapaca sc、sin function vs. fsin instruction、
  what is my pointer 2、what is my pointer 3

本当に止まったのは、Greetings CGI、Small Image Uploader 2、no win func の3問です。

## 数字の読み方（注意）

- 所要時間は、run の最初から最後までのイベントの間隔です。待ち時間や放置した時間を含むので、作業していた時間そのものではありません。
  ksnctf には、何日も開いたままだった run がいくつかあります（最長で約1094分）。
- 「記録上の一発正解」は、METIS に記録された提出だけを数えています。Small Image Uploader 2 では、
  `prepare-browser` を通さずに推測した flag を1回提出して外しましたが、その1回は記録されていません。
- サイトの solves 数・難易度・公開日は、intake のときに保存した問題ページから読み取った値です。solves 数はその時点の数です。
- 技法カードを使ったかどうか（`cards_used`）は、まだ METIS に記録されていないので、常に null です。
- Claude Code の subagent がモデルを何回呼んだか、何トークン使ったかは測っていません。

## run の整理（`metis contest audit-unlisted`）

| 分類 | 件数 | 処置 |
|---|---:|---|
| 解けていて write-up がある unlisted の run | 58 | practice に変更 |
| 解けていて board で solved になっている unlisted の run | 1 | practice に変更 |
| 解けた問題を重複して開いた run | 96 | そのまま（集計の対象外） |
| 未解決の問題や、動作確認用（smoke、qemu など）の run | 32 | そのまま |

practice に変えたのは、split という仕組みができる前に解いた、主に ksnctf の run です。これで技法カードの検索と評価の対象に入ります。
held-out の run はありませんでした。

## 次に必要なこと

- カードを使ったかどうかを記録する（#157 の MUNIN の有無の比較に使う）。
- 解いた問題には答えが公開されているので、held-out には使えない。評価には、まだ解いていない問題（これからの Daily や B-SIDE）を、解く前に固定して使う（#155）。
