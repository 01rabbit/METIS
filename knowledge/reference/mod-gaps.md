# 防衛省サイバーコンテスト 収集の穴埋め（mod-2026-02.md / mod-trends.md の補遺）

U-25 学生大会（2026-11-29、運営 VLC セキュリティアリーナ）の準備用。既存の 2 ファイルにない型と落とし穴だけを書いた。U-25 大会そのものの解答は探していない。flag の値は書いていない。

## 読んだ URL
- https://kataware.hatenablog.jp/entry/2025/02/02/221013 （2025。既存カードとほぼ同じ。新しい点は少ない）
- https://takahoyo.hatenablog.com/entry/2024/02/27/232417 （2024）
- https://b1ue.x0.com/writeup/2023modctf/ （2023）
- https://zenn.dev/otty0507/articles/8c1904d236eb2b （2026、Cursor。問題一覧と個別記事へのリンク）
- https://zenn.dev/otty0507/articles/287fb191118480 （2026 木霊の防壁。AI が生成した writeup なので未検証）
- https://zenn.dev/saku0512/articles/e33e6df540df45 （2026、新しく見つけたもの）
- https://zenn.dev/koufu/articles/ee0c7f9d9f244c （2026、新しく見つけたもの。公式例題も含む）
- https://t45k.github.io/blog/mod_ctf_2026/ （2026、全問正解 16 位。技術の詳細はない）
- https://qiita.com/satoki/items/955302bf2615813bae5a （2026-02-05 の記事。優勝チームが AI エージェントをどう運用したか）
- https://el.jibun.atmarkit.co.jp/hfukkoshi/2022/09/post_34.html （2022 の参加記。問題の詳細はない）
- https://scan.netsecurity.ne.jp/article/2026/10/14/56443.html （過去問ページの報道。問題名は載っていない）

## 読めなかった URL
- https://moneyforward-dev.jp/entry/2026/02/13/142824 … 404。web.archive.org は取得ツールが拒否した。代わりの記事として T45K、satoki、saku0512、koufu を読んだ。検索の抜粋で分かったのは、3 人のチームで一般・団体部門 5 位、全 31 問を正解、`.claude/` で Claude Code をカスタマイズしたことだけ。
- https://www.mod.go.jp/j/approach/defense/cyber/c_contest/previous_exam.html … 403。内容は検索結果の抜粋から再構成した（下記）。
- https://ret2home.github.io/blog/CTF/modctf-2021/ … 検索の抜粋だけを見た。規約で問題の公開が禁止されているため、問題の詳細は書かれていない。

---

## 公式の過去問ページ（previous_exam.html）の 4 問
検索結果の抜粋から分かった範囲。**4 問とも 2026-02 大会の問題**で、カードは既存の mod-2026-02.md にある。
- 三角の綻び（Programming、難易度★☆☆）: 三角形のパターンを出す C コードを直す。
- 怪しい名前解決（Network）: 普通の DNS 通信に見える pcap から不審な通信を見つける。
- 二重の格子（Crypto）: 二重にかけた古典暗号。外側を解くと内側の鍵が分かる。
- 刻まれし証（Forensics）: SQLite3 の DB を調べる。
- 各問題には、必要な知識と、防衛省・自衛隊のサイバー分野とのつながりの解説がつく。運営が「紹介できる良問」として選んだ型なので、U-25 で同じ型（コード修正、DNS の流出、多段の古典暗号、DB の削除領域）が出ると想定して準備する。

## 2022 年以前の大会
- 第1回 2021-03-14: 9:00〜21:00 の 12 時間。Jeopardy 形式で、分野の内訳は公開されていない。227 人が参加し、1 位は st98。flag に全角文字を含める問題があったという感想がある。規約で問題の公開が禁止されているため、writeup は見つからない。
- 第2回 2022-08-21: 12 時間。応募 322 人、参加 289 人、満点 57 点、平均 6.01 点、1 位は 38 点。運営は株式会社デジタルハーツ。pcap の解析や、指定サーバへの実際の攻撃が出た。非常に難しく、大会後に問題ごとの正答率が配られた。こちらも writeup は見つからない。
- 運営の推移: デジタルハーツ（2022）→ バルク（〜2024）→ AGEST（2025）→ VLC（2026）。2021 と 2022 は 2023 以降と難度も形式も違うので、U-25 の準備にはあまり使えない。

---

## 追加カード

### [Pwn] 木霊の防壁（防衛省CTF・2026）— 既存カードの詳細化
- 見分け方: メニューに保存 / 表示（show）/ エコー（echo）がある。canary と PIE が有効。
- 解法: show が保存した文字列を `printf(buf)` で出すので、書式文字列の脆弱性がある。保存する文字列を `%27$p` にして canary を、`%31$p` にして main 内のアドレスを漏らし、main のオフセットを引いて PIE のベースを出す。echo には固定長バッファのスタック BOF がある。パディング、canary、saved RBP、`ret`（スタックのアラインメント用）、`pop rdi; ret`、`/bin/sh`、`system` の順で ret2system を組み、シェルで `cat flag*` を実行する。
- 道具: pwntools、checksec、ROPgadget、gdb。
- 落とし穴: writeup はバッファを 0x50 と書いているのに、canary までのオフセットを 72 としていて合わない。逆アセンブルで確かめる。既存カードは static-pie としているが、この writeup には canary と PIE しか書かれておらず、`system` が libc とバイナリのどちらにあるかも書かれていない。最初に checksec と `file` で確かめる。リーク（show）と BOF（echo）が別のメニューにあるので、同じ接続の中で順に使う。`%N$p` の N は環境で変わるので、手元で総当たりして確かめる。
- 出典: https://zenn.dev/otty0507/articles/287fb191118480 （AI が生成した writeup で未検証）

### [Pwn] 古き良き時代の響き（防衛省CTF・2026）— 落とし穴の補足
- 落とし穴: nc に `0xdeadbeef` と打つと ASCII 文字列として送られてしまう。`struct.pack` で作ったバイト列をパイプで流す。手元で実行しても flag はないので、必ずリモートに送る。オフセットは 0x4c−0xc で 64。目標値に 0x0a と NUL がないので、gets の途中で切れない。
- 出典: https://zenn.dev/koufu/articles/ee0c7f9d9f244c , https://zenn.dev/saku0512/articles/e33e6df540df45

### [Pwn] 崩れゆく防御（防衛省CTF・2026）— 前提の補足
- 落とし穴: win のアドレス（0x4017e5 の形）の下位 3 バイトだけを書く方法は、PIE なしで上位バイトがもともと 0 だから成り立つ。PIE ありの問題では使えない。バッファの大きさは writeup によって 76 と 80 と書かれているので、自分で測る。
- 出典: https://zenn.dev/saku0512/articles/e33e6df540df45

### [Crypto] 量子の足音（防衛省CTF・2026）— 別の解き方
- 解法: 逆元を使う代わりに、(c1−c2) を負巡回行列（256×256）にして z1−z2 との連立一次方程式を mod q で解く方法もある。
- 落とし穴: Python だけで掃き出し法を書くと遅い。q=8380417 は NTT を使える素数なので、NTT で逆元を求めると速い。行列が特異なら署名を取り直す。
- 出典: https://zenn.dev/saku0512/articles/e33e6df540df45

### [Crypto] 封印されし盤面の啓示（防衛省CTF・2026）— 補足
- 見分け方: 数独と Recipe は PNG の tEXt チャンクに入っている（exiftool か `pngcheck -t` で読める）。
- 落とし穴: Recipe の IV の連結順があいまいなので、候補の順序をすべて試すスクリプトにしておく。
- 出典: https://zenn.dev/saku0512/articles/e33e6df540df45

### [Crypto] 公式例題 Elliptical / eXclusive OR（防衛省CTF・2026 例題）
- 見分け方: 小さい素体上の楕円曲線で、a、b、p、G、秘密鍵が与えられ、公開鍵を求める。もう 1 問は data.bin と鍵の文字列。
- 解法: スカラー倍 dG をモジュラ逆元を使って計算する（SageMath なら `E(G)*d`）。もう 1 問は、鍵を繰り返してバイト単位で XOR する（`key[i % len(key)]`）。
- 道具: SageMath、CyberChef の XOR（UTF8 の鍵）、Python。
- 落とし穴: 鍵の文字列を 1 つの整数にまとめて XOR すると失敗する。手計算の結果がヒントと合わなかった例があるので、ライブラリで確かめる。
- 出典: https://zenn.dev/koufu/articles/ee0c7f9d9f244c

### [Misc] ピカッピカッッ（防衛省CTF・2026）— 道具と検算
- 解法: `nmap -sU -p5683 --script coap-resources` でリソースを一覧できる。`/sos` を光らせて `/history` を読み、既知の SOS（・・・－－－・・・）の並びになるかで、しきい値（短点 0.3 秒前後、長点 0.9 秒前後）を決める。それから `/start` の履歴を復号する。
- 落とし穴: 貼り付けた出力に CoAP の応答コード（`2.05` など）が混ざるので取り除く。
- 出典: https://zenn.dev/saku0512/articles/e33e6df540df45

### [Misc] 消えゆく残像（防衛省CTF・2026）— 別の抽出方法
- 解法: 括弧で囲まれた断片を grep し、英数字だけを残す方法でも抜き出せる。
- 落とし穴: 正規表現 1 回で済ませると取りこぼすことがある。`script` か `tee` で保存してフレームごとに処理する方が確実。
- 出典: https://zenn.dev/saku0512/articles/e33e6df540df45

### [運用] AI エージェントで解くときの注意（防衛省CTF・2026）
- 優勝チームの設計（satoki）:
  - CTFd から問題を取得し、問題ごとに隔離した sandbox で解かせて提出まで自動化した。
  - ヒントを開くと減点されるので、エージェントからは開けないようにした。Welcome のヒントには flag そのものが書いてあった。
  - VPN 設定ファイルは人が手で扱った。AI が書き換えて基盤を攻撃するおそれがあるため。
  - 誤答した flag は記録して二度と出さない。運営のサーバに負担をかけないため。同じ問題で誤答が続くときは、公式の flag が誤っている可能性も監視した。
  - 提出回数の制限は、規約のメールが届くまで分からなかった（結果として制限はなかった）。
  - XSS やリバースシェルなど外からの接続を待つ問題に備えて、エージェントごとに別のグローバル IP とポートを割り当てた。
  - 問題が壊れていたとき、運営への連絡手段はメールしかなかった。
- 妨げになったもの（otty0507）: reCAPTCHA つきの Web 問題と、Tor Browser が必要な問題（ブラウザ操作の MCP を設定していなかった）は AI だけでは解けなかった。指示があいまいだと、AI がリポジトリの最上位にファイルを作る。問題ごとにフォルダを分ける。
- 全問正解のチームでも、最後に残ったのは「突破された認証」（Tor）だった。人が手を動かし、AI にはヒントを出させて解いた（T45K）。U-25 の前に、sandbox から Tor の SOCKS を使えるか確かめておく。
- 出典: https://qiita.com/satoki/items/955302bf2615813bae5a , https://zenn.dev/otty0507/articles/8c1904d236eb2b , https://t45k.github.io/blog/mod_ctf_2026/

### [Web] 旗の下に必要な者だけが正しく並べばいいのです。（防衛省CTF・2025）— 題名と別解
- 見分け方: 既存カードの「並べ替えろ！」と同じ問題と考えられる（ソート用パラメータの SQLi）。正式な題名はこちらの可能性が高い。
- 解法: ブール型ブラインドより先に、ソートのパラメータの後ろで残りのクエリをコメントアウトし、WHERE などの絞り込みを外して全件を表示させる方法を試す。
- 落とし穴: 手間のかかる二分探索に入る前に、全件表示で済まないかを確かめる。
- 出典: https://kataware.hatenablog.jp/entry/2025/02/02/221013

### [全般] 総当たりの深追い（防衛省CTF・2025）
- 落とし穴: 広い範囲を総当たりするスクリプトを回し続けたことが失敗として挙がっている。止まったら問題文の条件を読み直す。`flag{}` のつけ忘れにも注意する。
- 出典: https://kataware.hatenablog.jp/entry/2025/02/02/221013

### [Crypto] Missing IV（防衛省CTF・2024）— 補足
- 落とし穴: 中身は ZIP 形式の ODT だった。先頭の 16 バイトを直した後、Office では開けなかったが、`unzip` で展開できた。先頭ブロックを作り直すときは、元の形式のヘッダ（`PK\x03\x04` と mimetype）を参考にする。
- 出典: https://takahoyo.hatenablog.com/entry/2024/02/27/232417

### [Forensics] NTFS File Delete / File Rename（防衛省CTF・2024）— Autopsy を使わない別解
- 解法: `qemu-img convert -O raw` で VHD を raw にし、`strings | grep` で削除されたデータを探す。Rename は、docx の ZIP シグネチャを raw のバイト列から探して特定する。Data Hide は、Windows でマウントして `dir /r` で ADS を一覧する。
- 道具: qemu-img、strings、hex エディタ、Windows VM。
- 落とし穴: ブラウザ（Chrome）が配布 ZIP をマルウェアとして止めることがある。準備の段階で、ダウンロード先とブラウザの保護設定を確かめておく。
- 出典: https://takahoyo.hatenablog.com/entry/2024/02/27/232417

### [Forensics] My Secrets（防衛省CTF・2024）— 補足
- 解法: `windows.filescan` で 7z が置かれたメモリ上のアドレスを特定してから `dumpfiles` する。
- 落とし穴: dump したファイルは `.dat` や `.vacb` のような拡張子になるので、`.7z` に変えて展開する。
- 出典: https://takahoyo.hatenablog.com/entry/2024/02/27/232417

### [Misc] UtterDarkness（防衛省CTF・2024）— 別解
- 解法: 明るさを上げなくても、StegSolve でビットプレーンとチャンネルを切り替えると見える。
- 道具: StegSolve、zsteg、Aperi'Solve。
- 出典: https://takahoyo.hatenablog.com/entry/2024/02/27/232417

### [Web] Insecure / Bruteforce（防衛省CTF・2024）— 別解と落とし穴
- 解法（Insecure）: ID を書き換えるだけでは弾かれた。正しい ID と誤った ID でリダイレクト先を比べ、成功のときの経路をサーバに通らせるようにリクエストを変える。
- 解法（Bruteforce）: ファイルを読めるようになったら、`/proc/<PID>/cmdline` の PID を総当たりして第 2 サービスの起動引数から認証情報を探す。
- 落とし穴: admin のパスワードを第 2 サービスに使い回しても通らなかった。
- 出典: https://takahoyo.hatenablog.com/entry/2024/02/27/232417

### [Network] Pivot（防衛省CTF・2024）— 別の道具
- 解法: `ssh -L` で 1 ポートだけ転送する代わりに、`ssh -D`（動的転送）と proxychains で内部ネットワークを nmap でスキャンしてから DB に入る方法もある。
- 落とし穴: Exploit は、ペイロードを入れた後に「公開」の操作をしないと実行されなかった。
- 出典: https://takahoyo.hatenablog.com/entry/2024/02/27/232417

### [Welcome] Welcome!（防衛省CTF・2023、2026）
- 見分け方: 規約を読み、VPN でつなぐことを確かめるための入門問題。
- 解法: 2023 は、問題文に書かれた連絡先のメールアドレスを答える問題だった。2026 はヒントに flag そのものが書いてあった（ヒントの減点に注意）。
- 落とし穴: 攻撃の問題だと思って時間を使わない。VPN の設定は人が手で行う。
- 出典: https://b1ue.x0.com/writeup/2023modctf/ , https://qiita.com/satoki/items/955302bf2615813bae5a

### [Programming] Regex Exercise（防衛省CTF・2023）— 補足
- 見分け方: flag 形式の文字列が大量にあり（ほとんどがおとり）、条件が順に並べて書かれている。
- 解法: 接頭辞、パターン、桁、単語の規則、末尾の数字の規則を 1 本の正規表現にまとめ、ちょうど 1 件に絞れるかを確かめる。
- 落とし穴: 条件の順序と境界（`^$`、`\b`）。複数件が当たったら、どれかの条件を読み落としている。
- 出典: https://b1ue.x0.com/writeup/2023modctf/

### [Forensics] The Deleted Confidential File / Their Perpetration（防衛省CTF・2023）— 落とし穴
- 落とし穴: Deleted は、復旧したアーカイブの中身ではなく、中のファイル名が flag だった。アーカイブは一覧（`unzip -l`、`7z l`）も見る。Perpetration で問題文に書かれているシリアル番号は、調査者自身の USB のもの（おとり）なので除いて、その近くにある別の USB の記録を探す。
- 出典: https://b1ue.x0.com/writeup/2023modctf/

### [Crypto] Administrator Hash / Password（防衛省CTF・2023）— 落とし穴
- 落とし穴: lsass のダンプにはセッションが複数あり、LM、NT、SHA1 の値が似ているので、Administrator の NT ハッシュを選ぶ。平文を求めるときは、手元のクラックより先にオンラインのハッシュ検索サービスを試す（公開 DB に登録済みだった）。ただし U-25 の規約で外部サービスへの送信が禁止されていないかを先に確かめる。
- 出典: https://b1ue.x0.com/writeup/2023modctf/

### [Pwn] Festival / Parrot（防衛省CTF・2023）— 落とし穴
- 落とし穴: Festival は符号つき整数の範囲（int32 の上限を超える個数）を確かめる。Parrot は、手元で読める flag とリモートの flag が違うので、オフセットは手元で求め、値は必ずリモートから読む。
- 出典: https://b1ue.x0.com/writeup/2023modctf/

### [Network] Analysis（防衛省CTF・2023）— 補足
- 解法: 3,000 行ほどのプロキシログを目で追わず、宛先のポートとドメインで集計し、大きな転送や通常と違うポートを探す。
- 出典: https://b1ue.x0.com/writeup/2023modctf/

---

## まだ取れていないもの
- Money Forward の記事本文（404。アーカイブも取得できない）。
- 木霊の防壁の確かな writeup。人が書いて検証したもの、正確なオフセット、static-pie かどうか。
- 公式の過去問ページの本文（403）。各問題の「なぜ必要か」の解説の中身。
- 2021〜2022 の問題の内容（規約で公開が禁止されているため writeup がない）。
- X の長文まとめ、note、GitHub にある 2026 の writeup は、この検索では新しく見つからなかった。
