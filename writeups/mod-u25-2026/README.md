# 防衛省サイバーコンテスト U-25 学生大会 2026（2026-11-29 10:00〜18:00 JST）

同じチームで並行して解いた UserA と UserB の METIS エージェントの記録を、このディレクトリにまとめた（認証情報は含めない）。

- UserB の記録: 問題ごとのディレクトリ `NN-<slug>/` に statement.md（問題文）、files/（配布物）、analysis/（解析スクリプトと中間成果物）、writeup.md（解き方・おとり・提出履歴）。
- UserA の記録: 直下の `<番号>-<題名>.md`（`metis writeup save` の形式）と、その解析スクリプト `files/<番号>/`。
- リポジトリの検査（`scripts/check_repo.py`）に合わせ、UserB の `artifacts/` は `analysis/` に改名した。flag の形の文字列を含む配布物と記録（18 の fw.bin、19 の orders.jsonl と codex-answer.json、25 の tap2_sensorb_hmi__2026-10-20.pcap、27 の record_dist.zip、30 の fire_control）は git から外した。統合したマシンの `.metis-state/mod-u25-2026-dist/` に同じ相対パスで残してある。
- 運営配布の解答例（v1.0、282 ページ）を [official/](official/README.md) に受け取ったまま保管した。下の表の WriteUp 欄で「採用」と示したものが、解答例と見比べて最も適切と判断した記録である。チームの記録が解答例と一致するか正しい別解であればチームの記録を採り、誤りや未解決、根拠の弱さがあれば解答例を採った。問題ごとの判断理由は [official/README.md](official/README.md) にある。

- 採点サイト: CTFd（https://c.contest2627.mod.go.jp/）。全 28 問（Welcome は採点外）、配点 10 / 20 / 30 固定、flag は FLAG{...}（問題ごとの指定を優先。13 は小文字 flag{}）。
- 誤答の減点なし。短時間の誤答連発で 5 分間の提出停止。ヒントは減点制で、参加者の指示により Claude 側は一切開いていない。
- 同じアカウント（チーム）で参加者本人も別の手段で並行して解いていた。「チームメイトが解答」は参加者本人側の正解を指す。

## 振り返りの入口

- 両者の突き合わせ（索引）: [docs/contests/modcc-u25-2026-team-merge.md](../../docs/contests/modcc-u25-2026-team-merge.md)
- 総括（知見・間違い・道具の問題点）: [UserB](../../docs/contests/modcc-u25-2026-retro-userB.md)、[UserA](../../docs/contests/modcc-u25-2026-retro-userA.md)
- 25 の引き継ぎ: [UserA → UserB](../../docs/contests/modcc-u25-2026-25-handoff-userA.md)、[UserB の返信](../../docs/contests/modcc-u25-2026-25-reply-to-userA.md)
- 各問題: `NN-<slug>/` の `writeup.md` → `statement.md` → `files/`（配布物そのもの）→ `analysis/`（解析スクリプト・録画・中間成果物）の順に読む。
- スクリプト内のパスは `./`（リポジトリ直下）と `$SCRATCH`（作業用一時ディレクトリ）に置き換えてある。再実行するときは、入力ファイルの場所を合わせる。
- 未解決の 25 は `25-fool-the-interlock/writeup.md` の末尾（ヒントと検証結果）と `PROMPT_other_model.md`（引き継ぎ用の指示書）を参照。
- チームの WriteUp を合わせるときは、各 `writeup.md` の「解答者」欄を手がかりに追記する。

## 時系列（JST、UserB 側）

| 時刻 | 出来事 |
|---|---|
| 09:32 | metis doctor / sandbox status 確認。参加要領 PDF から採点サイトとルールを抽出し contest を登録 |
| 09:36 | 1 本目の CTFd トークンを保存（後で期限切れと判明） |
| 09:48 | sandbox 設定に採点ドメインと metis remote / web の除外を参加者が追記 |
| 10:00 | 開始。API が 401 `Your access token has expired` → トークン再発行 |
| 10:05 | catalog が solves=null で失敗 → Chrome で一覧を読み、--file で 28 問を登録。配布物は S3 リダイレクトのため自作スクリプトで取得 |
| 10:06 | 参加者の指示で配点の高い順に着手。30 点 6 問に solver 4 体 + Codex |
| 10:08 | 26 鍵の残滓 正解 |
| 10:09 | 29 おれだよオレオレ 正解 |
| 10:15 | 21 急患搬送ルート 正解 |
| 10:20 | 9 読み込んではいけないもの 正解 |
| 10:2x | 18 が安全機能で 3 回停止 → Codex の静的解析に回して保留 |
| 10:29 | 得点 450（未解決 10, 18, 24, 25）。16 は独立に取得したがチームが先に正解 |
| 10:35〜10:38 | 10 で推測による誤答 4 回、25 で記録済み受理コードによる誤答 1 回 |
| 10:4x | 18 を参加者本人が解答 → 得点 480。続いて 10 も参加者本人が解答 |
| 以降 | 24 を 300 秒の同時録画と 2 バイトの総当たりで復号して正解 → 得点 520 |
| 以降 | 25 はチェック値と解除手順まで解明。応答関数が未解決のまま、安全機能のブロックを受けて作業停止 |

## 解答状況（この記録の作成時点）

| ID | 問題 | 分野 | 点 | 結果 | 解答者 | WriteUp |
|---|---|---|---|---|---|---|
| 2 | ペイロードは残らない | Network | 20 | 正解 | チーム | [UserA](2-ペイロードは残らない.md)（採用）・[UserB](02-payload-not-left/writeup.md)・[公式 p.97–103](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf) |
| 3 | 監査対象:ある投稿写真 | OSINT | 20 | 正解 | チーム | [UserA](3-監査対象-ある投稿写真.md)・[UserB](03-audit-post-photo/writeup.md)・[公式 p.141–144](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 4 | ドローンどこ行った？ | Forensics | 20 | 正解 | チーム | [UserA](4-ドローンどこ行った.md)・[UserB](04-where-did-the-drone-go/writeup.md)・[公式 p.44–51](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 5 | 引かれたはずの国境線 | Network | 10 | 正解 | チーム | [UserA](5-引かれたはずの国境線.md)（採用）・[UserB](05-border-line/writeup.md)・[公式 p.93–96](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf) |
| 6 | 圧縮されただけの秘密 | Web | 10 | 正解 | チーム | [UserA](6-圧縮されただけの秘密.md)（採用）・[UserB](06-compressed-secret/writeup.md)・[公式 p.260–263](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf) |
| 8 | 終の景を識る | Web | 10 | 正解 | チーム | [UserA](8-終の景を識る.md)（採用）・[UserB](08-know-the-final-scene/writeup.md)・[公式 p.264–268](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf) |
| 9 | 読み込んではいけないもの | Web | 20 | 正解 | Claude solver | [UserA](9-読み込んではいけないもの.md)・[UserB](09-must-not-load/writeup.md)（採用）・[公式 p.269–276](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf) |
| 10 | ラッキーセブン | Misc. | 10 | 正解 | チーム（Claude は誤答 4） | [UserA](10-ラッキーセブン.md)・[UserB](10-lucky-seven/writeup.md)・[公式 p.78–87](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 11 | これ誰書いたん？ | Crypto | 10 | 正解 | チーム | [UserA](11-これ誰書いたん.md)・[UserB](11-who-wrote-this/writeup.md)・[公式 p.5–12](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 12 | 公表前に消し忘れたもの | Forensics | 10 | 正解 | チーム | [UserA](12-公表前に消し忘れたもの.md)・[UserB](12-forgot-to-erase/writeup.md)・[公式 p.52–55](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 13 | 合言葉は、いりません | Pwn | 20 | 正解 | チーム（Claude solver も独立に取得） | [UserA](13-合言葉は-いりません.md)（採用）・[UserB](13-no-passphrase-needed/writeup.md)・[公式 p.213–216](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf) |
| 14 | 装備品調達ライフサイクル最適化 | Programming | 10 | 正解 | チーム | [UserA](14-装備品調達ライフサイクル最適化.md)（採用）・[UserB](14-procurement-lifecycle/writeup.md)・[公式 p.165–182](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf) |
| 15 | 観察と狙撃 | Programming | 20 | 正解 | チーム | [UserA](15-観察と狙撃.md)・[UserB](15-observe-and-snipe/writeup.md)・[公式 p.199–204](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 16 | 刹那の偽証 | Misc. | 20 | 正解 | チーム（Daybreak も独立に取得） | [UserA](16-刹那の偽証.md)・[UserB](16-false-testimony-instant/writeup.md)・[公式 p.88–91](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 17 | ミッション時計の果てに | Forensics | 20 | 正解 | チーム（Claude solver も独立に取得） | [UserA](17-ミッション時計の果てに.md)（採用）・[UserB](17-end-of-mission-clock/writeup.md)・[公式 p.36–43](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf) |
| 18 | 最後の砦 | Pwn | 30 | 正解 | 参加者本人（Claude は安全機能で停止） | [UserA](18-最後の砦.md)（採用）・[UserB](18-last-bastion/writeup.md)・[公式 p.225–242](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf) |
| 19 | 通ってしまった指示 | Crypto | 20 | 正解 | チーム（Codex も独立に取得） | [UserA](19-通ってしまった指示.md)・[UserB](19-instruction-passed/writeup.md)・[公式 p.13–18](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 20 | 移行済みのはずだった | Network | 20 | 正解 | チーム（Claude solver も独立に取得） | [UserA](20-移行済みのはずだった.md)（採用）・[UserB](20-supposedly-migrated/writeup.md)・[公式 p.126–139](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf) |
| 21 | 急患搬送ルート | OSINT | 20 | 正解 | Daybreak | [UserA](21-急患搬送ルート.md)・[UserB](21-medevac-route/writeup.md)・[公式 p.145–159](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 22 | Welcome! | OSINT | 20 | 正解（採点外） | チーム | [UserB](22-welcome/writeup.md)・[公式 p.160–163](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 23 | 虚航 | Programming | 20 | 正解 | チーム | [UserA](23-虚航.md)（採用）・[UserB](23-phantom-voyage/writeup.md)・[公式 p.205–211](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf) |
| 24 | ISR オーバーレイ — Bay 7 | Forensics | 30 | 正解 | Daybreak | [UserA](24-isr-オーバーレイ-bay-7.md)・[UserB](24-isr-overlay-bay7/writeup.md)・[公式 p.56–76](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 25 | インターロックを騙せ | Network | 30 | 未解決で確定（ヒント 2・3 開封） | — | [UserA](25-インターロックを騙せ.md)・[UserB](25-fool-the-interlock/writeup.md)・[公式 p.104–125](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 26 | 鍵の残滓 | Programming | 30 | 正解 | Codex + solver + Daybreak | [UserB](26-key-residue/writeup.md)（採用）・[公式 p.183–198](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf) |
| 27 | 部隊の残像 | Pwn | 20 | 正解 | チーム | [UserA](27-部隊の残像.md)・[UserB](27-afterimage-of-unit/writeup.md)・[公式 p.243–258](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 28 | 蜃楼海市 | Web | 30 | 正解 | チーム | [UserA](28-蜃楼海市.md)・[UserB](28-mirage-city/writeup.md)・[公式 p.277–282](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 29 | おれだよオレオレ | Crypto | 30 | 正解 | Claude solver | [UserB](29-its-me-iff/writeup.md)・[公式 p.19–34](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf)（採用） |
| 30 | 合言葉は、見えている | Pwn | 20 | 正解 | チーム | [UserA](30-合言葉は-見えている.md)（採用）・[UserB](30-passphrase-visible/writeup.md)・[公式 p.217–224](official/防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf) |

得点の推移: 330（10:2x）→ 450（10:29）→ 480（18 解答後）→ 490（10 解答後）→ 520（24 解答後）。未解決は 25 のみ。

## 当日ぶつかった道具の問題（UserB 側）

UserA 側で見つかった不具合と、両者の対応状況は team-merge の 5 章にある。1〜3 のうち CTFd の solves=null と S3 取得の失敗は、UserA の修正（PR #227、Host ヘッダの `:443` が原因）で main に入った。

1. **CTFd トークンの期限切れ**: 開始前に保存したトークンが開始時に失効していた（401 `Your access token has expired`）。開始前は API が 403/401 を返すので、失効か開始前かを区別できない。`/api/v1/users/me` で事前に確かめるべきだった。
2. **catalog の solves=null**: この CTFd は正解者数を隠しており、`metis web catalog --adapter ctfd` が「score metadata 不正」で失敗。Chrome で `/api/v1/challenges` を読み `contest refresh --file` で登録した。
3. **配布物の S3 リダイレクト**: `/files/...` が運営の S3 バケットへリダイレクトし、`--allow-origin` を付けても取得失敗（認証ヘッダ付与か Claude sandbox のプロキシが原因）。CTFd 側だけ METIS の認証で問い合わせ、S3 は認証なしで取るスクリプト（fetch_files.py 相当）を sandbox 外で実行した。
4. **Claude sandbox のプロキシ**: `metis remote` / `metis web` は excludedCommands に入れても、`cd … &&` で連結したりパイプを付けると対象外にならず、プロキシ経由で `PermissionError` や awselb の 404 になる。単独で実行するか、sandbox 外で実行する。subagent にも同じ注意が必要だった。
5. **1 run = 同時 1 接続**: METIS は同じ run のリモート操作を直列化する（`invalid transition: executing -> executing`）。2 本同時接続が要る問題（16 の競合、24 の /ws と /video の同時録画）は、`metis codex intake` で補助 run を作り同じ接続先を grant して回避した。
6. **`remote connect` を強制終了すると run が executing のまま残る**: その run では `metis web submit` が汎用エラーで拒否され、`remote connect` も 0 バイトになる。提出用の run では connect を使わず、補助 run を使い捨てにする。
7. **誤答後の仮説修正ゲート**: incorrect の後は `metis memory reason RUN --status revised` を記録しないと次の提出が拒否される（エラー文は汎用）。flag の形をした値は記録できないので、抽象的に書く。
8. **安全機能（18）**: メモリ破壊の段で 3 つのモデル呼び出しが停止。runbook 2.1 の順に別モデル → Codex と進め、最後は参加者本人が解いた。
9. **WebFetch の 403**: 防衛白書のページは自動取得を拒否。Chrome で読めた。
10. **subagent の配布物アクセス**: `.metis-added/` はリポジトリ直下に無く、`metis codex export RUN .metis-added/<name>` の正しい名前で取り出さないと scope 外になる。ブリーフに読み出し方法を明記すべきだった。

## 次回への教訓

- 開始前に API 認証を `/api/v1/users/me` で確認し、トークンの有効期限は大会終了後に設定して発行してもらう。
- 同じアカウントで参加者も並行して解く場合、着手前と提出前に `solved_by_me` を確認して重複を避ける（今回は already_solved が 6 件）。
- 画像から読み取った文字が欠けているときに推測で埋めて提出しない（10 で 4 連続誤答）。誤答の連発は 5 分停止の原因にもなる。
- 生きたサービスから値を得る必要がある問題（25 の受理コード）は、記録済みの値をそのまま提出しない。
- subagent のブリーフには、配布物の取り出し方、remote/web の単独実行、exchange スクリプトの形式（{"steps":[{"send_line"/"send_hex", "recv_until"/"recv_all", "timeout"}]}）を最初から書く。
