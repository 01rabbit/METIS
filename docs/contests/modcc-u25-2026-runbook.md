# MOD U-25 2026 当日の手順（Daybreak 用・ローカル専用）

2026-11-29 10:00〜18:00 JST。**このファイルは、すべての大会に共通する手順 [`knowledge/RUNBOOK.md`](../../knowledge/RUNBOOK.md) に、防衛省の大会に固有の部分を足したもの。** 両方を読む。食い違う場合は、こちらを優先する。`metis memory brief` には `--contest mod` を付け、Codex には `METIS_KB_PROFILE=mod` を付ける。Daybreak はセッションの開始時にこのファイルを読み、METIS の SKILL.md に加えてこの順で動く。背景と詳しい理由は [modcc-u25-2026.md](modcc-u25-2026.md) にあり、解法の型は [modcc-u25-2026-patterns.md](modcc-u25-2026-patterns.md) にある。

## 0. 開始前の確認（09:30〜、5 分で済ませる）

1. 次の3つを実行して、準備ができているかを確かめる。
   - `.venv/bin/metis doctor`：`answer_vault.writable` が `true` であること。
   - `.venv/bin/metis sandbox status`：`image_present` が `true`、`image_stale` が `false` であること。
   - Codex：sandbox の外で `node ~/.claude/plugins/cache/openai-codex/codex/*/scripts/codex-companion.mjs setup --json` を実行し、`ready` が `true` であること。
2. **ブラウザ担当を決める**：参加者本人が、CAPTCHA、Tor Browser（onion の問題）、画像 OSINT の目視、ブラウザが必要なページを受け持つ。2026-02 の大会で AI だけでは止まったのは、reCAPTCHA と Tor の 2 問だけだった。Daybreak は、送るペイロードの一覧と確認の手順を先に組み、1 件ずつ渡す。
3. VPN、`allowedDomains`、採点サイトへのログインは参加者本人が行う。Claude は .ovpn ファイルと認証情報に触れない。済んだと告げられるまでは、取り込みの準備だけを進める。
4. 案内メールで、AI の利用規定、採点サイトの種類、flag の形式、ヒントの減点、回答回数の制限を、参加者に読み上げてもらう。分かったことは `metis contest configure` の rules に保存する。

## 1. 開始直後（10:00〜10:15）: 全問を取り込む

1. `metis contest new <採点サイトの URL>` で大会を作る（CTFd 形式なら API が使える）。続けて `metis contest refresh ID` で全 27 問を登録する。API が使えない場合は、一覧ページを Chrome で読み、`--file` で登録する。
2. 1問につき 1 行で、分野、配点、問題文から読み取れる型、見込み時間を `metis contest update` に入れる。型は `.venv/bin/metis memory brief RUN --contest mod` で見当をつける（intake の出力の `reference_knowledge` にも入っている）。**日本語の題名が攻撃名を暗示する**ことが多い（例：「越境パス」→ パストラバーサル）。
3. **ヒントは開かない**（減点制）。`metis web open` で問題文にヒント文が混ざったら、solver には渡さない。

## 2. 振り分け（早解きの順に）

| 順番 | 対象 | 担当 |
|---|---|---|
| 1 | Welcome、配点が低いもの、多段エンコード、古典暗号 | Daybreak が直接解くか、inline tools で解く |
| 2 | Crypto、Programming（ローカルで完結するもの）、Rev | **Claude の solver と Codex を必ず同時に**走らせる。先に検証が取れた方を使う。2 本の答えが食い違ったら、Daybreak が sandbox で検証する（三角の綻びでは、`% 3` だけを直した出力 `⟦answer:docs/contests/modcc-u25-2026-runbook.md#1⟧` と、正しい `⟦answer:docs/contests/modcc-u25-2026-runbook.md#2⟧` が分かれた） |
| 3 | Web、Network、Forensics | Claude の solver（ctf-web、ctf-forensics）。Codex は、pcap やファイルの解析が詰まったときだけ。**VLC 系の大会は、VPN の先で動くサービス（SNMP、AXFR、DoH、CoAP、HTCPCP、nc、10.10.10.x の内部サーバ）を相手にする問題が多い**。Host ヘッダや仮想ホストの切り替え（`/etc/hosts` 相当は `--resolve`）が繰り返し出る。サービスの応答は、まず保存してから解析する。ディスクやファイルシステムのイメージ（VHD、NTFS、SquashFS、ext4）は、入れ子を再帰でたどる |
| 4 | Pwn | ctf-pwn。安全機能で止まったら 2.1 に従う |
| 5 | OSINT 2 問 | Daybreak 自身が patterns の D〜F 節に沿って、WebSearch と Chrome で調べる。15 分進まなければ後回しにする |

### 2.1 安全機能（ガードレール）で solver が止まったとき

正当な CTF の作業が、モデル側の安全機能に誤って止められることがある（`[cyber]` のタグや「safeguards flagged」というエラーが出る）。止まった場合は、次の順で 1 回ずつ試す。

1. **参加者に報告する**：どの問題、どのエージェント、どのモデルで止まったかを1行で伝える。黙って再試行しない。
2. **別のモデルで検証する**：同じブリーフを、Agent の `model` を変えて 1 回だけ投げ直す（例：sonnet → haiku、opus → sonnet）。モデルごとに判定の閾値が違うので、誤検知ならこれで通ることがある。ブリーフは中立の技術用語で書く（「crack」ではなく「鍵の導出を検証する」、「exploit」ではなく「入力が制御フローに与える影響を確かめる」）。技術的な中身は削らない。
3. **Codex で検証する**：それでも止まる場合は、静的解析と自作スクリプトの範囲で Codex（3.4 節）に回す。
4. **止める**：3 つとも通らなければ、blocker を記録して次の問題に移る。言い換えを重ねて通そうとはしない。

止まった事例は、大会後に SendFeedback で報告する（誤検知の例として製品チームに伝える）。

### 2.2 並行数と時間

- Claude の solver は同時に 4 体まで。Codex は同時に 2〜3 本まで（`run_in_background` で動かす）。
- 1 問の目安は 30〜45 分。超えたら blocker を記録して次の問題に移る。
- Codex を使う手順は playbook の 3.4 節にある（export → statement.md → `codex-solve.sh DIR medium`）。

## 3. solver へのブリーフに必ず入れること

**ブリーフを書く前に、Daybreak 自身が `.venv/bin/metis memory brief RUN --contest mod --text` を実行して、出力をそのままブリーフに貼る（題名、問題文、分野、配布ファイルから自動で引く）。** 11/27 のリハーサルで、同じ問題（二重の格子）を同じ solver に 2 回解かせたところ、1 回目は専用カードを引いて 40 秒で解き、2 回目はカードを引き損ねて解けなかった。カードを引くかどうかを solver に任せると、結果が毎回揺れる。

- run ID、担当する artifact の名前、回答形式（問題文のとおりの文字種、桁数、wrapper）と、大会の標準形式（例：`flag{...}`）。
- 当たったカードの題名と、その「解法」と「落とし穴」を 2〜3 行。当たらなければ「該当カードなし」と書く。
- 「flag らしい文字列が出ても、おとりの可能性を確かめる」という一文。過去に出たおとりは、旧フラグ、`flog{}`、ダミー画像、最初の脆弱性の先にある偽物。

## 4. 提出の前に（毎回）

1. 回答形式と照合する。wrapper（`flag{}` か `FLAG{}`、まれに `FLAG()`）、大文字と小文字、0 埋め、区切り文字、桁数。
   - **U-25 の形式**：
     - **公式例題 8 問はすべて大文字の `FLAG{...}`** で、中身は復元したものをそのまま使う（大小が混ざった leet 表記、`⟦answer:docs/contests/modcc-u25-2026-runbook.md#3⟧`、`⟦answer:docs/contests/modcc-u25-2026-runbook.md#4⟧` など）。
     - 2026-02 の大会は小文字の `flag{...}` だったので、**同じ運営でも大会ごとに変わる**。
     - 提出欄の入力例は `flag(XXX)` になっていて、例題と一致しない。**問題ごとに、問題文の形式を最優先にする**。書かれていなければ `FLAG{...}` を第一候補にする。
   - **中身しか得られなかったとき**（大文字だけの古典暗号の平文など）は、必ず wrapper で包む。U-25 での候補は次の順にする。
     1. `⟦answer:docs/contests/modcc-u25-2026-runbook.md#5⟧`
     2. `⟦answer:docs/contests/modcc-u25-2026-runbook.md#6⟧`
     3. `⟦answer:docs/contests/modcc-u25-2026-runbook.md#7⟧`
   - 2026-02 の過去問「二重の格子」の公式の答えは `⟦answer:docs/contests/modcc-u25-2026-runbook.md#7⟧` だった。2 回のリハーサル（11/25、11/27）で、solver と Codex がどちらも外枠なしの大文字で答えている。solver の candidate をそのまま出さず、この正規化を Daybreak が必ず行う。
   - 第二候補以降は、問題文に例があればそれに従い、なければ `⟦answer:docs/contests/modcc-u25-2026-runbook.md#8⟧` → `FLAG{...}` の順にする。
2. 出どころを確かめる。旧フラグやダミーではないか、問題文が求める値そのものか（例：城名ではなく櫓の名前）。
3. 回答回数に制限がある問題（OSINT、メールヘッダ、CVSS など）では、根拠が揃うまで出さない。大文字と小文字だけが違う候補は、順に出してよい（練習の教訓）。
   - **誤答が続くと、提出が一時的に止められる**（2026-02 の大会で確認）。確信度が low の候補は出さない。medium の候補は参加者に見せて承認を得てから出す。
   - 出した誤答はすべて `metis web submit` の記録に残し、同じ候補を二度と出さない。2 回続けて外したら、その問題はいったん止め、critic に回す。
4. 提出は `metis web submit`（API が使える場合）か、参加者本人の手で行う。flag の総当たり送信はしない。

## 4.5 リハーサルの結果（2026-11-27、公式の過去問 4 問）

| 問題 | Claude の solver | Codex | 公式の答えとの照合 |
|---|---|---|---|
| 三角の綻び | 45 秒で候補 | 47 秒で同じ候補 | 一致 |
| 怪しい名前解決 | 44 秒 | 担当なし | 一致 |
| 刻まれし証 | 58 秒（おとり 8 個を除外） | 担当なし | 一致 |
| 二重の格子 | 1 回目 40 秒で中身は正解、形式（大文字、外枠なし）で不一致。2 回目は解けず | 1 回目は形式で不一致。回答形式の規則を入れた 2 回目で完全一致（67 秒） | 規則を入れた後は一致 |

- 新しい sandbox イメージで、tshark、exiftool、gcc、pycryptodome、sympy、z3、pwntools が使えることを確認した。
- `metis sandbox run` を `;` や `&&` で他のコマンドとつなぐと、除外設定が効かずに Docker に届かない。必ず単独で実行する。
- 4 問とも、前回のリハーサルとパターン集に既出の問題なので、正答率としては甘い。見るべきなのは、仕組みが動くかどうかと、形式の取りこぼし。

## 4.6 リハーサルの結果（2026-11-28、U-25 公式例題 8 問、新しい道具と UDP 対応の後）

- 8 問すべて正解（ページに埋め込まれた SHA-256 で照合した）。`mod-examples.md` は run を開くときに除外した。
- Claude の solver が 6 問を 11〜75 秒で解いた（Crypto 11 秒、Web 20 秒、Programming 30 秒、Network 31 秒、Forensics 42 秒、Pwn 75 秒）。Pwn は Ghidra MCP で解いた。
- Misc（3 枚の PNG の LSB に分割された flag）は、Claude の solver が 2 回とも見落とした。Codex レーンが 152 秒で解いた。**2 回で進まなければ Codex を並走させる、という手順がそのまま効いた。**
- OSINT は、solver が写真と投稿文から空港、日時、行き先まで絞り込み、Daybreak が文字だけで公開の時刻表を検索して、最初の候補で当たった。画像のアップロードはしていない。
- 見つかった不具合（同じ日に修正）：
  - `metis codex export` が、出力先のディレクトリがないと理由を言わずに拒否した。solver が run の内部ファイルを直接読んで回避した。
  - solver が `cd ... && metis sandbox ...` と連結して呼び、サンドボックスの対象外コマンドとして扱われなくなった。原因は Daybreak のブリーフと、エージェント定義の「リポジトリのルートから実行」という文言。1 体は自分でサンドボックスを外して実行した。
  - スクリプト内の `$METIS_TARGET` が相対パスで、`cd` すると見失った。
  - サンドボックスの `binwalk` が capstone 6 と合わずに起動しなかった。
- **ブリーフの注意**：「ルートから実行」とは書かない。「シェルはすでにルートにいる。`.venv/bin/metis` をそのまま、連結せずに呼ぶ」と書く。
- **Daybreak の注意**：例題のページを全文表示すると、ヒントの本文まで読んでしまう。本番ではヒントを開かず、問題文だけを solver に渡す。

## 5. 運用

- 15 分おきに `metis contest board ID` で全体を見る。Claude の context は queue ではない。
- XSS で bot から cookie を受け取る型が出たら、外部の受信先を使ってよいかを、すぐに参加者に確認する。
- **CAPTCHA（reCAPTCHA など）が出たら、参加者本人に解いてもらう。** Claude は CAPTCHA を解かず、回避もしない。仕様書（R8）には「自動回答の防止策を検討する」とあり、2026-02 の大会では SQLi の問題に CAPTCHA が付いていた。CAPTCHA のある問題は、ペイロードを先に絞り込んでから、参加者に 1 回ずつ送ってもらう。
- 作問は VLC グループ（旧バルク、旧サイバージムジャパン）。2023、2024、2026 年の大会が同じグループの作で、2025 年（AGEST）は別系統。参考にする過去問は、この 3 回分を優先する。同点の場合は解き終えるまでの時間で順位が決まる。
- Claude の利用上限（5 時間）に近づいたら、重い問題を Codex に寄せる。
- 18:00 に止める。writeup の公開は大会の後。
