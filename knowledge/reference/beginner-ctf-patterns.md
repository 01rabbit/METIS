# 初級〜中級 CTF 解法パターン集（追補: WaniCTF / IERAE / picoCTF）

作成日: 2026-11-26。`seccon-patterns.md` の続き。そちらにある型は書かず、新しい型と既存の型への補足だけを書いた。
writeup の要点を自分の言葉でまとめた。flag の値は書いていない。

## 調査メモ（先に読む）

- **WaniCTF 2025 / 2026 は見つからなかった。** CTFtime の WaniCTF ページ（https://ctftime.org/ctf/935 ）には 2023 と 2024 しかない。主催 wani-hackase の GitHub にも `wanictf2024-writeup` までしかない。2024 の公式 writeup（https://github.com/wani-hackase/wanictf2024-writeup ）の未収録の問題から型を取った。公式 writeup の各 README は難易度を level 1〜5 で書いている。
- **CakeCTF 2024 / 2025 も見つからなかった。** 主催者 theoremoon の公開リポジトリは `cakectf2023-public` が最後。開催されていない可能性が高い（未確認）。
- **IERAE CTF 2025** は公式 writeup が GMO サイバーセキュリティの blog に分野別にある。web / pwn / crypto / reversing は読めた。misc は 403 で読めなかった。warmup は 100〜300 solves、easy は 50〜150 solves 程度。
- **picoCTF 2025 / 2026** は Forensics が手厚い。2026 はディスクイメージ（MBR + ext/FAT）を The Sleuth Kit で読む問題がシリーズ化している（DISKO、Timeline、Forensics Git）。メモリダンプの問題は 2025 の BitLocker-2 だけ確認できた。
- **TSG LIVE、Kogcoder** は調査できなかった（検索の上限に達した）。**Daily AlpacaHack** はトップページを見ただけ。毎日 1 問、Web / Pwn / Crypto / Misc が Welcome〜Hard で出る。Misc が多く、jail 系も予定に入っていた。
- 傾向: 学生向けの大会では「サーバと対話する計算問題」は、計算そのものより**往復回数・レート制限・タイムアウト**が壁になる。問い合わせをまとめて送れるかを最初に確認する（下の Programming の型）。

---

## Forensics

### [Forensics] パーティション付きディスクイメージを TSK で読む（オフセット計算）
- 見分け方: `.img`/`.dd` に `file` をかけると「DOS/MBR boot sector」と出て、ファイルシステム名が出ない。`mmls` で複数のパーティションが見える。
- 解法: `mmls img` で各パーティションの開始セクタを見る。TSK のコマンドには `-o <開始セクタ>` を付ける（`fls -o 2048 -r img`）。マウントするならバイト単位のオフセット（開始セクタ × 512）を `mount -o ro,loop,offset=...` に渡す。一番大きいパーティションが root のことが多い。
- 道具: `mmls`、`fdisk -l`、`fls`、`icat`、`fsstat`、`mount`（サンドボックス内で）。
- 落とし穴: セクタサイズが 512 でないイメージがある（`mmls` の表示を見る）。オフセットなしで `fls` をかけると「Cannot determine file system type」になる。writeup の inode 番号はイメージごとに違うので使い回さない。
- 出典: https://hackmd.io/@rQiQNyOSQSugD7W5zujjHA/rkyuv0BnWe （Forensics Git 0 / Timeline 0, picoCTF 2026）

### [Forensics] 削除済みファイルを fls -d で探して icat で取り出す
- 見分け方: 問題文に「消した」「削除」。FAT32 や ext のイメージ。`strings` では断片しか出ない。
- 解法: `fls -r -d -o OFF img` で削除済みのエントリだけを一覧する（`*` 付き）。目的のファイルの inode（FAT ではディレクトリエントリ番号）を `icat -o OFF img INODE > out` で取り出し、`file` で種類を確かめる。`.gz` なら `gunzip` する。
- 道具: The Sleuth Kit、`file`、Autopsy、`photorec`（エントリが消えている場合）。
- 落とし穴: 削除済みファイルのうち、クラスタが上書きされて壊れているものもある。中身が壊れていたら別の候補を試す。簡単な回では `strings img | grep` だけで出る（DISKO 1）。
- 出典: https://hackmd.io/@rQiQNyOSQSugD7W5zujjHA/rkyuv0BnWe （DISKO 4, picoCTF 2026）

### [Forensics] タイムライン（MAC 時刻）で異常なファイルを見つける
- 見分け方: 問題文に「timeline」「いつ」。ファイル数が多く、名前では怪しいものが分からない。
- 解法: `fls -r -m / -o OFF img > body` でボディファイルを作り、`mactime -b body > tl.txt` で時刻順に並べる。他と大きく離れた時刻（数十年前など）や、証拠隠滅の操作（`shred` の実行、シェル履歴 `.ash_history`/`.bash_history` の作り直し）の直前に作られたファイルを探す。見つけたら `icat` で中身を出してデコードする。
- 道具: `fls -m`、`mactime`、Autopsy の Timeline、`plaso`（重い）。
- 落とし穴: 時刻は改ざんできるので「一番古い」「一番新しい」の両端を見る。痕跡が消されている場合は、消す操作の直前の出来事に注目する。
- 出典: https://hackmd.io/@rQiQNyOSQSugD7W5zujjHA/rkyuv0BnWe （Timeline 0 / 1, picoCTF 2026）

### [Forensics] イメージ内の .git から消された履歴を戻す（log / reflog / objects）
- 見分け方: ディスクイメージやアーカイブの中に `.git` がある。作業ツリーから番号付きのファイルが 1 つ欠けている。
- 解法: `find / -name .git` で見つけ、リポジトリを手元にコピーしてから調べる。`git log -p --all` で削除前の内容を見る。`git log` に出ないときは `git reflog`（`.git/logs/HEAD`）で巻き戻されたコミットを探す。それもなければ `git fsck --lost-found` や `.git/objects` を `git cat-file -p` で直接読む。
- 道具: git、`git show <commit>:<path>`。
- 落とし穴: `git reset --hard` や `checkout` は作業ツリーを書き換えるので、必ずコピー上で行う。読み取り専用マウントでは git が書き込めずに失敗する。`git show` で読むだけなら書き込みは要らない。
- 出典: https://hackmd.io/@rQiQNyOSQSugD7W5zujjHA/rkyuv0BnWe （Forensics Git 0 / 1 / 2, picoCTF 2026）

### [Forensics] BitLocker で暗号化されたディスクイメージ（弱いパスワード / メモリから鍵）
- 見分け方: `fsstat` や `xxd` で `-FVE-FS-` のシグネチャがある。問題文に「パスワードが弱い」、またはロック解除中に取ったメモリダンプが一緒に配られる。
- 解法: 弱いパスワードなら `bitlocker2john img` でハッシュを出し、hashcat（mode 22100）か john で辞書攻撃する。パスワードが強くメモリダンプがあるなら、Volatility 2 の BitLocker プラグインで FVEK（ボリューム暗号鍵）を取り出す。`dislocker -V img -u<pass>`（または `-k fvek`）で復号済みのファイル `dislocker-file` を作り、それを読み取り専用でマウントする。
- 道具: `bitlocker2john`、hashcat、dislocker、Volatility 2 と BitLocker プラグイン、ntfs-3g。
- 落とし穴: dislocker の出力は flag ではなく、もう一度マウントするイメージ。マウントに失敗しても、復号済みファイルを `grep -a 'picoCTF{'` すれば見つかることがある。Volatility 2 はプロファイルを合わせる必要がある。
- 出典: https://zenn.dev/tetsurou/articles/d232c9075e318e （Bitlocker-1 / 2, picoCTF 2025）

### [Forensics] Windows イベントログ（.evtx）を事象 ID で絞る
- 見分け方: `.evtx` が配られ、問題文が「インストールした」「起動すると何もしない」「ログオンでシャットダウンする」のような出来事の連なり。
- 解法: 出来事を事象 ID に対応させて絞る（例: ソフトのインストールは MsiInstaller の 1033 など、Run キーの書き換えは Sysmon 13 やレジストリ監査、シャットダウンは 1074）。各イベントのメッセージ欄に Base64 の断片があり、攻撃の時系列の順に並べてつなぐ。
- 道具: `evtx_dump.py`（python-evtx）、`chainsaw`、`EvtxECmd`、Windows のイベントビューアー、`grep` で Base64 らしい文字列を探す。
- 落とし穴: flag が 3 か所に分かれているなど、1 件見つけて終わりにしない。断片の順番は ID 順ではなく出来事の順。
- 出典: https://zenn.dev/tetsurou/articles/d232c9075e318e （Event-Viewing, picoCTF 2025）

### [Forensics] 画像のヘッダの寸法を書き換える（JPEG の SOF）
- 既存の「画像のステガノグラフィ」カードの PNG IHDR の話を JPEG に広げる補足。
- 見分け方: 表示が 10×10 ピクセルなど極端に小さいのに、ファイルサイズが大きい。
- 解法: `FF C0`（SOF0。`FF C2` などもある）を探し、その中の高さと幅（各 2 バイト、ビッグエンディアン）を大きくする。値を少しずつ増やし、文字が読めるところで止める。JPEG には CRC がないので PNG より簡単。
- 道具: hex エディタ、`exiftool`（元の寸法の確認）、Python で書き換えて複数サイズを一度に出す。
- 落とし穴: 大きくしすぎると範囲外が緑や灰色で埋まり、それを答えと誤る。幅を間違えると文字が斜めにずれるので、ずれ方から正しい幅を推測する。
- 出典: https://github.com/wani-hackase/wanictf2024-writeup （for/tiny_10px, WaniCTF 2024）

### [Forensics] 一部が塗られた QR コードを固定パターンから直す
- 見分け方: QR コードの画像の一部が塗りつぶされ、スキャンできない。
- 解法: QR の固定部分（3 隅の位置検出パターン、タイミングパターン、位置合わせパターン、周囲の余白）を画像エディタで描き直す。データ部分は誤り訂正に任せる。読めなければ、型番情報と形式情報の領域を確かめる。
- 道具: GIMP などの画像エディタ、`zbarimg`、スマートフォンの読み取り、手作業が難しければ QRazyBox（形式情報から手で復元できる）。
- 落とし穴: モジュールの格子がずれると読めない。分からないデータ部分を想像で塗ると、誤り訂正でも直せなくなる。
- 出典: https://github.com/wani-hackase/wanictf2024-writeup （for/codebreaker, WaniCTF 2024）

### [Forensics] Docker イメージの中間層・ビルドキャッシュに残った秘密
- 見分け方: 配布物の `docker-compose.yaml` が公開レジストリ（ECR Public、Docker Hub、GHCR）のイメージを指す。multi-stage build で「途中で消したから安全」と書いてある。タグに `latest` 以外（`cache` など）がある。
- 解法: レジストリのタグ一覧を見る。BuildKit のキャッシュ（`--cache-to`）は通常のイメージではないので `docker pull` できない。`skopeo copy docker://... dir:out` で取り出し、各レイヤ（tar）を別々のディレクトリに展開して `find`/`grep` する。通常のイメージなら `docker history --no-trunc` やレイヤごとの展開で、後の層で消されたファイルを探す。
- 道具: skopeo、crane、dive、`tar`、`file`。
- 落とし穴: `latest` だけ見て終わる。レイヤを 1 つのディレクトリに重ねて展開すると、whiteout（削除の印）で目的のファイルが消える。docker の操作はサンドボックス内で行う。
- 出典: https://github.com/wani-hackase/wanictf2024-writeup （mis/cachedhash, WaniCTF 2024）

### [Forensics] 0/1 や 16 進のテキストをバイト列に戻してマジックナンバーを見る
- 見分け方: 長い `0`/`1` の列、または 16 進文字列だけのファイル。
- 解法: 空白と改行を除き、8 文字ずつ（16 進なら 2 文字ずつ）バイトに変換して保存する。先頭バイトを見る（`FF D8 FF` なら JPEG、`89 50 4E 47` なら PNG、`50 4B` なら zip）。分かった形式で開く。
- 道具: CyberChef（From Binary → Detect File Type → Render Image）、`xxd -r -p`、Python。
- 落とし穴: ビット順が逆（LSB が先）や 7 ビット区切りのこともある。先頭がシグネチャにならなければ区切り方を変える。
- 出典: https://zenn.dev/juck28/articles/d206bef05496d8 （Binary Digits, picoCTF 2026）

### [Forensics] 画像ステガノの補足: チャネルごとの LSB と stepic
- 既存の「画像のステガノグラフィ」カードへの補足。
- 見分け方: 問題名やヒントが色（RED など）を示す。複数の画像のうち 1 枚だけ寸法の割にファイルが大きい。
- 解法: `zsteg -a img.png` で R/G/B/A のチャネルごと、ビット順ごとの LSB を総当たりする。出てきた文字列が Base64 ならデコードする。`zsteg` で出ず、Python 製の問題なら `stepic -d -i img.png` を試す。
- 道具: zsteg、stepic、StegSolve、aperisolve。
- 落とし穴: 全チャネル合成だけ見ると見落とす。サイズ比較で怪しい 1 枚を先に絞る。
- 出典: https://zenn.dev/tetsurou/articles/d232c9075e318e （RED / flags are stepic, picoCTF 2025）

---

## Network（pcap）

### [Network] パケットの並びは時刻順とは限らない（タイムスタンプで並べ直す）
- 既存の「TCP ストリームを追う」カードへの補足。
- 見分け方: 各パケットの末尾に短い Base64 がある。Wireshark の Time 列に負の値や前後の逆転がある。
- 解法: `tshark -r f.pcap -T fields -e frame.time_epoch -e tcp.payload` で時刻と中身を出し、時刻でソートしてからつなぐ。Base64 は断片ごとにデコードしてからつなぐ（`=` のパディングが途中に入るため）。
- 道具: tshark、`sort -n`、Python。
- 落とし穴: キャプチャ順（frame 番号順）で読むと文字が入れ替わる。断片をつないでからまとめてデコードすると、途中の `=` で壊れる。
- 出典: https://zenn.dev/tetsurou/articles/d232c9075e318e （Ph4nt0m 1ntrud3r, picoCTF 2025）, https://hackmd.io/HtXENiZJQG-w1EsEOZINpg

### [Network] 配布スクリプトの変換を pcap のペイロードに逆にかける
- 見分け方: pcap と一緒に送信側の Python が配られ、各バイトに定数を足す、XOR するなどの処理をしてから送っている。
- 解法: 送信方向のペイロードだけを集めてつなぎ（`tshark -Y 'tcp.len>0 && ip.src==X' -T fields -e tcp.payload`）、スクリプトの処理を逆に適用する（足し算なら `(b - k) % 256`）。結果の先頭バイトでファイル形式を確かめて保存する。
- 道具: tshark、scapy（`rdpcap` して `pkt[TCP].payload`）、Python。
- 落とし穴: Ethernet + IP + TCP のヘッダを固定長（54 バイト）で切ると、TCP オプションがあるときにずれる。scapy や tshark にペイロードを取り出させる。再送の重複を除く。
- 出典: https://zenn.dev/juck28/articles/d206bef05496d8 （Silent Stream, picoCTF 2026。分野は reversing）

### [Network] HTTP POST の中身が XOR されている → 既知平文で鍵を出す
- 見分け方: 複数の POST に Base64 があり、デコードしても読めない。pcap の他の場所に鍵の材料（ID、IMSI、ユーザ名）がある。
- 解法: POST の本文を順につないで Base64 デコードする。flag の接頭辞（`picoCTF{` など）を既知平文として XOR し、鍵の先頭を得る。鍵の候補（pcap 内の ID の部分文字列など）と照らし合わせ、繰り返し鍵として全体を復号する。
- 道具: Wireshark（Follow HTTP Stream）、CyberChef（XOR）、Python。
- 落とし穴: 鍵は材料の一部（末尾の数桁など）だけのことがある。既知平文から出た鍵の断片と一致する位置を探す。
- 出典: https://hackmd.io/@rQiQNyOSQSugD7W5zujjHA/rkyuv0BnWe （Rogue Tower, picoCTF 2026）

### [Network] TLS 復号の補足: 自分で通信して鍵ログを取り、ハンドシェイクの中を読む
- 既存の「TLS 通信の復号」カードへの補足。pcap が配られず、サーバとの TLS の中に手がかりがある型。
- 見分け方: サーバがクライアント証明書を要求し、正しい CA で署名した証明書でも「正しくない」と返す。手がかりがハンドシェイク（CertificateRequest の拡張）に隠れている。
- 解法: `SSLKEYLOGFILE=keys.log curl ...` で鍵ログを残しながら `tcpdump -w cap.pcap` で通信を録る。`editcap --inject-secrets tls,keys.log cap.pcap out.pcapng` で鍵を pcap に埋め、Wireshark で TLS 1.3 のハンドシェイクを読む。拡張（例: `oid_filters`）の値を ASN.1 として読み、それに合う証明書を作り直す。
- 道具: openssl（鍵、CSR、署名）、curl（`--cert --key --cacert --resolve`）、tcpdump、editcap、Wireshark。
- 落とし穴: TLS 1.3 では CertificateRequest も暗号化されるので、鍵ログなしでは見えない。サーバ証明書の CN がホスト名と違うときは `--resolve` で名前を合わせる。tcpdump はサンドボックス内で行う。
- 出典: https://github.com/wani-hackase/wanictf2024-writeup （web/tls_spec, WaniCTF 2024。level 5）

### [Network] SSH のポート転送で内部サービスに届かせる（git-shell でも -R は効く）
- 見分け方: SSH のアカウントが配られるがシェルは `git-shell` などで制限されている。Web アプリが「localhost の LDAP/DB にだけ接続を許す」と、ホスト名だけを許可リストで調べている。
- 解法: 手元で偽のサーバ（LDAP など）を立て、`ssh -N -R 5678:localhost:1234 git@host` でターゲット側の localhost:5678 を自分のサーバにつなぐ。Web アプリには `ldap://localhost:5678` を渡す。ホスト名は許可リストを満たし、ポートは調べられていない。
- 道具: `ssh -L/-R/-N`、Docker で立てる OpenLDAP、`ldapsearch`。
- 落とし穴: コマンド実行ではなく転送が目的。`authorized_keys` に `no-port-forwarding` があれば使えない。偽サーバは主催者が許す範囲で、手元のサンドボックス内で立てる。
- 出典: https://github.com/wani-hackase/wanictf2024-writeup （mis/devserv, WaniCTF 2024）

---

## Programming（サーバと対話する計算問題）

### [Programming] 往復回数がボトルネック → 入力をまとめて送る（パイプライン）
- 既存の「nc で多数回の問答を自動化する」カードへの重要な補足。
- 見分け方: 1 ステージに数千回の入力を求め、それが 100 ステージある。全体に数分の時間制限がある。サーバが 1 回ごとに結果を返すが、こちらの次の入力は前の結果に依存しない。
- 解法: 1 ステージ分の入力を改行でつないで 1 回の `send` で送り、その後でまとめて読む。`recvuntil` を 1 行ごとに呼ぶと往復の遅延（RTT）× 回数がかかり、時間切れになる。読みすぎた分はバッファに残して次のステージの解析に回す。
- 道具: pwntools（`send(b"\n".join(lines) + b"\n")`）、Python の `socket` と `TCP_NODELAY`、または `python3 gen.py | nc host port`。
- 落とし穴: 入力が前の応答に依存する部分だけは逐次にする。受信の区切り（`OK` など）をまたいだデータを捨てない。
- 出典: https://gmo-cybersecurity.com/blog/ierae-ctf-2025-writeup-crypto/ （Baby MSD / MSD, IERAE 2025。分野は crypto）

### [Programming] 確率的に一番多い答えを選ぶ（ベンフォードの法則・分布の偏り）
- 見分け方: 「多数の値のうち、最も多い先頭の数字を答えよ」のように、厳密には決まらないが偏りがある量を問う。こちらが法（mod）などの条件を選べる。
- 解法: 偏りが最大になる条件を選ぶ。例えば法を `2 × 10^30` にすると、剰余の先頭桁が 1 になる範囲が半分を超えるので、答えはほぼ必ず 1 になる。条件を選べない場合でも、ランダムな大きい数の先頭桁は 1 が最も多い（ベンフォード）。
- 道具: Python で手元で分布を試す（数万回のシミュレーション）。
- 落とし穴: 確率的なので失敗する回がある。成功率を手元で見積もり、失敗したら再接続する。条件（`M >= 10^30` など）を破るとサーバが終了する。
- 出典: https://gmo-cybersecurity.com/blog/ierae-ctf-2025-writeup-crypto/ （Baby MSD / MSD, IERAE 2025）

### [Programming] API が配列を受け付けるならレート制限をまとめ送りで越える
- 見分け方: Web の「proof of work を 100 万回送れ」のような問題で、1 回ずつ送ると `rate limit exceeded` になる。リクエストの本文が JSON 配列。
- 解法: DevTools の Network タブから「Copy as cURL」でリクエストを再現する。要素 2 個の配列を送って進み方が 2 増えるか確かめ、増えれば大きな配列を作って 1 回で送る。
- 道具: ブラウザ DevTools、curl、Node.js や Python で JSON を生成。
- 落とし穴: セッション Cookie を付け忘れる。本文のサイズ上限に当たったら分割する。
- 出典: https://github.com/wani-hackase/wanictf2024-writeup （web/pow, WaniCTF 2024）

### [Programming] 送られてくるバイナリを毎回自動で解析する（自動 rev）
- 見分け方: サーバが ELF を base64 などで送り、1 秒以内に中の秘密値を答えさせる。これを 20 回など繰り返す。
- 解法: 最初の数個を手で解析し、秘密値がバイナリのどこにあるか（`.rodata` の定数、`cmp` の即値、特定の命令の後ろ）を見つける。そのパターンを `re` や pwntools の `ELF`、capstone で機械的に抜くスクリプトにして、受信→抽出→送信を回す。
- 道具: pwntools（`ELF`、`disasm`）、capstone、`objdump -d`、Python の `re`。
- 落とし穴: 受け取ったバイナリは実行しない（静的に抜く）。毎回少しずつ形が違うことがあるので、失敗した回のバイナリを保存して見直す。
- 出典: https://zenn.dev/juck28/articles/d206bef05496d8 （Autorev1, picoCTF 2026）

### [Programming] 生のバイト（0xFF など）や関数アドレスを入力として送る
- 見分け方: 「このバイト列を入力せよ」と言われ、印字できない値（0x80 以上）や、バイナリ中の関数のアドレスを求められる。
- 解法: 端末から打たず、pwntools か `python3 -c 'import sys; sys.stdout.buffer.write(b"\xff"*N)' | nc` で bytes のまま送る。アドレスは `ELF('./bin').symbols['func']` を `p32`/`p64` で詰める。
- 道具: pwntools、Python の `sys.stdout.buffer`。
- 落とし穴: Python 3 の `print("\xff")` は UTF-8 で 2 バイト（`c3 bf`）になる。サーバ側が `input()` で読むなら、そもそも bytes を受け取れないことがあるので配布コードを読む。
- 出典: https://zenn.dev/juck28/articles/d206bef05496d8 （bytemancy 0〜3, picoCTF 2026）

---

## Crypto

### [Crypto] ハッシュを見せて平文を答えさせる（長さで種類を判定 → 辞書・塩の総当たり）
- 見分け方: nc でハッシュが出て「元の文字列は?」と聞かれる。または塩付きハッシュと候補のリスト。
- 解法: 16 進の長さで種類を判定する（32 文字 MD5、40 文字 SHA-1、64 文字 SHA-256）。塩なしなら CrackStation などの既知ハッシュ検索か `hashcat -m 0/100/1400` と rockyou。塩が短い（16 進 2 文字など）なら、候補 × 塩の全組み合わせを手元でハッシュして比べる。個人情報から作られたパスワードなら CUPP で候補を作る。
- 道具: hashcat、john、`hashid`、Python `hashlib`、CUPP。
- 落とし穴: 塩の位置（前か後ろか）、区切り文字、大文字小文字、末尾の改行の有無で一致しなくなる。配布の検査スクリプトがあれば、その形式に完全に合わせる。
- 出典: https://zenn.dev/tetsurou/articles/0c7662d5e13f3c （hashcrack / Guess My Cheese 2, picoCTF 2025）, https://zenn.dev/juck28/articles/d206bef05496d8 （Password Profiler, picoCTF 2026）

### [Crypto] RSA の補足: n が偶数・多素数を factordb で確認
- 既存の「RSA の素因数が簡単に分かる」カードへの補足。
- 見分け方: n の最下位桁が偶数。または n が大きいのに factordb に完全な分解が載っている。
- 解法: 重い攻撃の前に `n % 2`、小さい素数での試し割り、factordb を必ず確認する。素因数が 3 個以上なら φ はすべての `(p_i - 1)` の積。
- 道具: factordb（Web か `factordb-python`）、sympy。
- 落とし穴: 2 素数の前提で φ を作る。素因数の積が n に戻るかを確かめずに進める。
- 出典: https://zenn.dev/tetsurou/articles/0c7662d5e13f3c （EVEN RSA CAN BE BROKEN???, picoCTF 2025）, https://kur0sh1r0.gitbook.io/ctf-writeups/picoctf-2026/cryptography （ClusterRSA, picoCTF 2026）

### [Crypto] RSA の秘密指数 d が小さい（Wiener の攻撃）
- 見分け方: e が n と同じくらい大きい（普通は 65537）。ソースで d を短いビット長（n の 1/4 未満）で作っている。
- 解法: e/n の連分数展開の各近似分数 k/d を候補にし、φ = (ed - 1)/k から p, q を二次方程式で求めて n に戻るか確かめる。d が n^0.25 より大きく n^0.292 未満なら Boneh-Durfee（格子）を使う。
- 道具: `owiener`（pip）、RsaCtfTool、SageMath の `continued_fraction`。
- 落とし穴: 候補 d は試しに暗号化と復号を往復させて検証する。Boneh-Durfee のスクリプトはパラメータ調整が要り、時間がかかる。
- 出典: https://kur0sh1r0.gitbook.io/ctf-writeups/picoctf-2026/cryptography （Small Trouble, picoCTF 2026）

### [Crypto] 同じ n と小さい e で、差が既知の 2 つの平文（Franklin-Reiter）
- 見分け方: 同じ n、e（3 など）で 2 つの暗号文があり、平文の差（`m2 = m1 + d`）が分かる。
- 解法: `Zmod(n)` 上の多項式 `f1 = x^e - c1`、`f2 = (x + d)^e - c2` の GCD を取ると `x - m1` が出る。定数項の符号を反転して m1 を得る。
- 道具: SageMath（SageCell で可）。多項式の GCD は自作関数で書く（Sage の `gcd` は合成数の法で使えないことがある）。
- 落とし穴: 主係数が可逆でないと割り算で失敗する。`.monic()` で正規化する。定数項の符号を間違える。
- 出典: https://kur0sh1r0.gitbook.io/ctf-writeups/picoctf-2026/cryptography （Related Messages, picoCTF 2026）

### [Crypto] LFSR の出力を鍵にする / 小さい LFSR を総当たり
- 見分け方: 初期状態とタップ位置が与えられる。または状態が 8 ビットなど小さい。LFSR の出力で AES 鍵を作る、または直接 XOR する。
- 解法: 与えられた初期状態から配布コードと同じ手順で出力ビットを作り、鍵（128 ビットなら 16 バイト）にして復号する。状態が小さければ全シード（256 通りなど）を試し、flag の接頭辞が出るものを選ぶ。
- 道具: Python、PyCryptodome。状態が長く出力しか分からない場合は Berlekamp-Massey（SageMath の `berlekamp_massey`）。
- 落とし穴: タップの番号を左から数えるか右から数えるか、出力するのが先頭ビットか末尾ビットか。間違えてもそれらしい鍵ができるので、復号結果で確かめる。各ステップで状態をビット幅でマスクし忘れる。
- 出典: https://kur0sh1r0.gitbook.io/ctf-writeups/picoctf-2026/cryptography （cryptomaze / shift registers, picoCTF 2026）

### [Crypto] 非線形部分を抜いた自作 AES（全体が線形 → 暗号文の XOR で鍵が消える）
- 見分け方: AES を自作していて、SubBytes（S-box）がない、または恒等写像。既知の平文と暗号文の組がある。
- 解法: S-box がないと暗号化は `C = L(P) ⊕ K'`（L は線形、K' は鍵だけで決まる）になる。2 つの暗号文を XOR すると鍵の項が消え、`L(P1 ⊕ P2)` が残る。L の逆（逆 MixColumns と逆 ShiftRows を各ラウンド分）をかけて平文の差を出し、既知の平文と XOR する。
- 道具: Python。配布コードの関数を流用し、鍵を全部 0 にした逆変換を作る。
- 落とし穴: 逆 MixColumns の係数（0e, 0b, 0d, 09）と ShiftRows の向きを配布コードに合わせる。1 か所でも違うと結果が壊れる。
- 出典: https://kur0sh1r0.gitbook.io/ctf-writeups/picoctf-2026/cryptography （Black Cobra Pepper, picoCTF 2026）

### [Crypto] Diffie-Hellman の自分側の秘密が配られている
- 見分け方: p、g、相手の公開値 A と、自分の秘密値 b が全部ファイルにある。共有値で XOR している。
- 解法: `s = pow(A, b, p)` で共有値を計算し、配布コードと同じ方法で鍵にする（例: `s % 256` の 1 バイトで XOR）。
- 道具: Python。
- 落とし穴: 鍵の作り方（下位 1 バイト、SHA-256、文字列化してからハッシュなど）を配布コードと完全に同じにする。
- 出典: https://kur0sh1r0.gitbook.io/ctf-writeups/picoctf-2026/cryptography （Shared Secrets, picoCTF 2026）

### [Crypto] ストリーム暗号の nonce 使い回し（ChaCha20 / AES-CTR）
- 見分け方: 同じ鍵と nonce で複数の既知メッセージを暗号化して見せてくれる。
- 解法: 既知の平文 ⊕ 暗号文で鍵ストリームが分かる。それを自分の平文に XOR すれば任意の暗号文を作れる。認証タグ付き（ChaCha20-Poly1305、GCM）なら、2 つのメッセージから Poly1305 / GHASH の鍵を連立方程式で求めてタグも偽造する（難しい。中級以上）。
- 道具: Python、PyCryptodome、SageMath（タグの鍵を求めるとき）。
- 落とし穴: 出力の並び（暗号文、16 バイトのタグ、12 バイトの nonce）をソースで確かめて正しく切る。作れるのは既知メッセージの長さまで。
- 出典: https://zenn.dev/tetsurou/articles/0c7662d5e13f3c （ChaCha Slide, picoCTF 2025。writeup ではタグ偽造は未解決）

### [Crypto] 暗号化オラクルで文字の対応表を作る（換字・アフィン暗号）
- 見分け方: 「好きな文字列を暗号化できる（回数制限あり）」＋「この暗号文の元を当てよ」。接続ごとに鍵が変わる。
- 解法: 回数制限の中で、なるべく多くの文字を含む文字列を暗号化してもらい、平文と暗号文の文字の対応を作る。アフィン暗号（`c = a·p + b mod 26`）なら 2 文字分の対応で a, b を連立方程式で解き、残りは計算する。
- 道具: Python（`pow(a, -1, 26)`）、dCode。
- 落とし穴: 目標の暗号文に塩（余計な文字）が付いていることがある。対応は接続ごとに作り直す。
- 出典: https://zenn.dev/tetsurou/articles/0c7662d5e13f3c （Guess My Cheese 1, picoCTF 2025）

### [Crypto] 時刻由来の鍵の補足: ヒントの時刻の前後を探す
- 既存の「鍵空間が小さいので総当たり」カードへの補足。
- 見分け方: 鍵が `sha256(str(int(time.time())))` などで作られ、だいたいの時刻がヒントにある。
- 解法: ヒントの時刻 ± 数時間を 1 秒ずつ試し、復号結果の接頭辞で判定する。
- 落とし穴: 配布コードが途中で時刻の変数を上書きしていることがあるので、コードの通りに動かして同じ鍵になるか確かめる。unpad の例外を捕まえる。
- 出典: https://kur0sh1r0.gitbook.io/ctf-writeups/picoctf-2026/cryptography （Timestamped Secrets, picoCTF 2026）

---

## Pwn

### [Pwn] システムコールの戻り値の検査ミス → わざと失敗させる（mmap の MAP_FAILED）
- 見分け方: `mmap` の結果を `if (!buf)` で調べている（失敗時の値は NULL ではなく `(void*)-1`）。SIGSEGV のハンドラが flag を出す。サイズを入力で決められる。
- 解法: `mmap` を失敗させる入力（長さ 0 は EINVAL になる）を与え、`-1` 番地に書かせて SEGV を起こす。
- 道具: man ページ（`man 2 mmap` の RETURN VALUE）、gdb。
- 落とし穴: 大きいサイズでは Linux が遅延割り当てするので `mmap` は成功し、OOM で殺されるだけ。`malloc`、`fopen`、`read` など、関数ごとに失敗時の値を man で確かめる。
- 出典: https://gmo-cybersecurity.com/blog/ierae-ctf-2025-writeup-pwn/ （Length Calculator, IERAE 2025 warmup, 313 solves）

### [Pwn] 入力を失敗させて未初期化バッファを表示させる（EOF とスタックの残り）
- 見分け方: `fgets`/`read` の戻り値を見ずに、そのままバッファを `printf("%s")` する。前の処理で秘密をスタックに置き、`memset` で消している（最適化で消されることがある）。`alloca` の大きさを入力で決められる。
- 解法: 先に秘密を読み込む処理を呼ぶ。次に、同じスタック位置にバッファが来る大きさ（gdb で調べる）を選び、何も送らずに EOF を送る。`fgets` が失敗し、古い秘密がそのまま表示される。
- 道具: gdb（pwndbg）、pwntools の `p.shutdown('send')`、Python `socket.shutdown(SHUT_WR)`。
- 落とし穴: 1 文字でも送ると `fgets` が NUL 終端を書いて残りを壊す。リモートでは Ctrl-D ではなく送信側だけを閉じる（half-close）。`sleep` が入っていると応答が遅いので、最後まで受信する。
- 出典: https://gmo-cybersecurity.com/blog/ierae-ctf-2025-writeup-pwn/ （Stdio Studio, IERAE 2025 easy, 57 solves）

### [Pwn] scanf の数値読み込みで書き込みを飛ばす（canary を壊さない）
- 見分け方: ループで `scanf("%lf")` や `scanf("%d")` を配列に繰り返し、範囲外まで読む。Canary が有効で、普通に溢れさせると `stack smashing detected` になる。win 関数のアドレスが表示される。
- 解法: canary の位置に当たる回では `+`、`-`、`.` など数値として読めない（が入力を消費する）文字を送る。`scanf` は変換に失敗し、書き込み先を変えない。その後の回で戻りアドレスを win のアドレス（`%lf` なら `struct.unpack('<d', p64(addr))[0]` の double 表記）で上書きする。
- 道具: gdb（GEF の `tele`）、pwntools、Python `struct`。
- 落とし穴: 数字でない文字（`a` など）を送ると入力バッファに残り、以降の `scanf` がすべて失敗する。`+` や `-` は消費されて残らない。アドレスを double に直すときの精度に注意する（`repr` で全桁出す）。
- 出典: https://github.com/wani-hackase/wanictf2024-writeup （pwn/do_not_rewrite, WaniCTF 2024）

### [Pwn] 開いたままのファイル記述子を読む（seccomp で open 禁止）
- 見分け方: アップロードしたプログラムを seccomp 付きで実行し、`open` が禁止され `read`/`write` は許される。サーバのソースが実行前に `flag.txt` を開き、閉じていない（`O_CLOEXEC` なし）。
- 解法: 継承された fd（3 以上、例では 7）から `read` して `write(1, ...)` する小さなプログラムを書く。fd 番号が分からなければ 3〜20 を順に読む。
- 道具: nasm（`-f elf64`）、`ld --strip-all`、`ls -l /proc/self/fd`（手元で確かめる）。
- 落とし穴: C で書くと libc の起動処理が禁止 syscall を呼んで殺され、サイズ制限も超える。アセンブリで syscall だけを使う。1 回の `read` で全部読めるとは限らない。
- 出典: https://github.com/wani-hackase/wanictf2024-writeup （mis/toybox, WaniCTF 2024）

---

## Web

### [Web] 自作のエスケープ / アンエスケープの順番の誤りで XSS
- 見分け方: サーバに手書きの `escape`/`unescape` 関数があり、`unescape` の置換順が `escape` の逆順になっていない（`&amp;` を先に戻すなど）。サニタイズの後に Markdown を変換する。クライアントが結果を `innerHTML` に入れる。
- 解法: 処理の順番（sanitize → Markdown 変換 → escape → unescape）を紙に書き、二重にエスケープされた実体参照（`&amp;lt;` など）が最後にタグに戻る入力を作る。Markdown の画像記法 `![](...)` の URL 部分から属性を抜けて `onerror` を入れる方法もある。できた URL をボットに報告して Cookie を受け取る。
- 道具: ブラウザ DevTools、手元で同じ関数を動かす Node.js、受信サーバ（主催が許す範囲で）。
- 落とし穴: サニタイザの置換が別の危険な文字列を作ることがある。長さ制限（1024 文字など）。
- 出典: https://gmo-cybersecurity.com/blog/ierae-ctf-2025-writeup-web （Warmdown, IERAE 2025 warmup, 135 solves）

### [Web] CSP がページごとに違う → CSP のないページを iframe で埋める
- 見分け方: `/user/ID` には `script-src` を制限する CSP があるが、同じ origin の `/username/ID` には CSP がない。入力欄が 2 つあり、片方は CSP のあるページ、片方は CSP のないページに出る。
- 解法: CSP のないページに `<script>` を置き、CSP のあるページに `<iframe src="/username/ID">` を入れる。iframe の中は同じ origin なので `document.cookie` を読める（`parent.document` も触れる）。報告機能でボットに開かせる。
- 道具: `curl -I` で各パスのレスポンスヘッダ（CSP）を比べる、受信サーバ。
- 落とし穴: iframe 側は iframe のレスポンスの CSP が適用される。親ページの CSP の `frame-src` / `child-src` が iframe を許すか確かめる。Cookie に HttpOnly が付いていたら別の方法が要る。
- 出典: https://github.com/wani-hackase/wanictf2024-writeup （web/noscript, WaniCTF 2024）

### [Web] 文字数の数え方の違い（コードポイントと UTF-16）で配列が溢れる
- 見分け方: スキーマ検証（ajv の `maxLength` など）で長さを制限した後、JS で `str.split("")` や `str.length` を使う。
- 解法: 絵文字など BMP 外の文字（サロゲートペア）は、`maxLength` では 1 文字、`split("")` や `.length` では 2 つに数えられる。上限ちょうどの BMP 外の文字を送ると、後段の処理の配列が想定の 2 倍になり、余った要素が sandbox の外に挿入される。
- 道具: Node.js で `[..."😀"].length` と `"😀".length` を比べる。
- 落とし穴: Python の `len` はコードポイント、JS の `length` は UTF-16 単位、DB の `VARCHAR` はバイトや文字で数える。どこでどの単位かを表にする。
- 出典: https://gmo-cybersecurity.com/blog/ierae-ctf-2025-writeup-web （Slide Sandbox, IERAE 2025 easy, 3 solves。easy 表記だが難しい）

---

## Misc / General Skills

### [Misc] ファイルを読める普通のコマンド（jq / sudo できるエディタ）
- 見分け方: Web やシェルで、許されたコマンド（`jq` など）の引数だけを指定できる。`sudo -l` に NOPASSWD のエディタやページャがある。
- 解法: `jq -R . /flag`（`-R` で JSON でないファイルも 1 行ずつ文字列として読む）。パスが分からなければシェルのグロブ `/*` を渡す。`sudo` できる `vim`/`nano`/`less` は、GTFOBins に載っている方法でシェルを開くか、`/etc/sudoers` を書き換える。
- 道具: GTFOBins（https://gtfobins.github.io/ ）、`sudo -l`。
- 落とし穴: グロブがシェルで展開されるか（引数が直接 `execve` に渡ると展開されない）をソースで確かめる。`-r` を付けないと文字列が JSON エスケープされて出る。
- 出典: https://github.com/wani-hackase/wanictf2024-writeup （mis/jq, WaniCTF 2024）, https://zenn.dev/juck28/articles/d206bef05496d8 （SUDO MAKE ME A SANDWICH / ABSOLUTE NANO, picoCTF 2026）

### [Misc] 何層にも重ねたエンコードを 1 層ずつはがす
- 見分け方: Base64 をデコードすると 16 進、それをデコードすると `%xx`……のように続く。
- 解法: CyberChef の Magic（Intensive mode）で候補を出し、1 層ずつ出力を見て次の層を決める。典型の順: Base64 → hex → URL → ROT13。何十層も同じなら `while` ループで自動化する。
- 道具: CyberChef、Python（`base64`、`binascii`、`urllib.parse.unquote`、`codecs.decode(s, 'rot13')`）。
- 落とし穴: ROT13 や Base32 は見た目が似ている。まとめて変換せず、各層の出力を確認する。
- 出典: https://zenn.dev/juck28/articles/d206bef05496d8 （MultiCode, picoCTF 2026）

### [Misc] 大量の同じ行から違う行だけを抜く・分割ファイルを結合する
- 見分け方: 同じ文が何千行も続くテキスト。`part_aa`、`part_ab`… のような分割ファイル。
- 解法: `grep -v '繰り返しの文'` または `sort | uniq -c | sort -n` で少数派の行を出す（順番が要るなら `grep -vn` で行番号を残す）。分割ファイルは `cat part_* > all.zip` でつなぎ、`file` で確かめて展開する。
- 道具: `grep`、`sort`、`uniq`、`cat`、`split` の命名規則。
- 落とし穴: `uniq` は隣り合う行しかまとめないので先に `sort` する。ただし sort すると順番が崩れる。
- 出典: https://hackmd.io/HtXENiZJQG-w1EsEOZINpg （Chalkboard, picoCTF 2025）, https://zenn.dev/juck28/articles/d206bef05496d8 （Piece by Piece, picoCTF 2026）

### [Misc] 壊れたコードを直して動かす（Rust / Python の fixme）
- 見分け方: 「このプログラムを直せば flag が出る」。コンパイルエラーや実行時エラーの出るソースが配られる。
- 解法: エラーメッセージを上から 1 つずつ直す（Rust なら `return` の型、`println!("{}", x)` の書式、`&mut` の付け忘れ）。直さずに、復号処理（XOR など）を Python に移して実行してもよい。
- 道具: `cargo`/`rustc`、Python。コンパイラは手元に入れておく（サンドボックスのイメージに Rust があるか事前に確かめる）。
- 落とし穴: 関数のシグネチャと呼び出し側の両方を直す。
- 出典: https://hackmd.io/HtXENiZJQG-w1EsEOZINpg （Rust-Fixme 1 / 2, picoCTF 2025）

---

## 主な情報源

- WaniCTF 2024 公式: https://github.com/wani-hackase/wanictf2024-writeup （for / mis / web / pwn の各 README）
- IERAE CTF 2025 公式: https://gmo-cybersecurity.com/blog/ierae-ctf-2025-writeup-web , https://gmo-cybersecurity.com/blog/ierae-ctf-2025-writeup-pwn/ , https://gmo-cybersecurity.com/blog/ierae-ctf-2025-writeup-crypto/ , https://gmo-cybersecurity.com/blog/ierae-ctf-2025-writeup-reversing/ （未読）
- picoCTF 2025: https://zenn.dev/tetsurou/articles/d232c9075e318e （Forensics）, https://zenn.dev/tetsurou/articles/0c7662d5e13f3c （Crypto）, https://hackmd.io/HtXENiZJQG-w1EsEOZINpg
- picoCTF 2026: https://zenn.dev/juck28/articles/d206bef05496d8 , https://kur0sh1r0.gitbook.io/ctf-writeups/picoctf-2026/cryptography , https://hackmd.io/@rQiQNyOSQSugD7W5zujjHA/rkyuv0BnWe （Forensics）
- Daily AlpacaHack: https://alpacahack.com/daily （一覧のみ）
- 未調査: CakeCTF 2024/2025（開催が確認できない）、WaniCTF 2025/2026（同）、IERAE 2025 の misc（403）、TSG LIVE、Kogcoder の CTF。
