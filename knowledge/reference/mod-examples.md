# 防衛省サイバーコンテスト 公式例題の手法カード

調査日: 2026-11-27。対象は大会前に公開された公式例題と、その公式の解答・解説。U-25 本番の解答は調べていない。flag の値は書かず、形式だけ書いた。

## 回ごとの公式例題

| 回 | 公式例題 | 掲載先 |
|---|---|---|
| U-25 学生大会（2026-11-29、VLC セキュリティアリーナ） | 8 問。Web「灯台下暗し」、Network「外部へ接続してみた？」、Cryptography「ヴィジュネル暗号」、Programming「フィボナッチ数」、Pwn「ノートパソコンのジーニー」、Forensics「かわいい犬の写真」、Misc「レオナルドダヴィンチの秘密」、OSINT「フライトトラッキング」 | https://c.contest2627.mod.go.jp/example/ （各問に `<分野>-answer.html` の解答・解説ページあり） |
| 2026-02 大会（VLC セキュリティアリーナ） | 10 問。Web「頭隠して尻隠さず」、Network「hop! hop! hop!」「SS」、Crypto「Triple Decodes」「Elliptical」、Programming「何回ループする？」「Double」、Pwnable「猫 > ワン!」、Forensics「弱いパスワード」、Trivia「eXclusive OR」 | https://cc2026storage.z11.web.core.windows.net/ （現在 404。Wayback 20260326052812 の版を読んだ。答えと解説は同じページのモーダル内） |
| 2025-02 大会 | 公式例題は見つからなかった。2024-12-01 時点の公式ページ（Wayback）に例題への言及もリンクもない。登録フォームは req.qubo.jp | — |
| 2024-02 大会 | 公式例題は見つからなかった。2024-01-14 時点の公式ページ（Wayback）に例題への言及もリンクもない | — |
| 2023-08 大会 | 公式例題は見つからなかった。2023-07-05 時点の公式ページ（Wayback）に例題への言及もリンクもない | — |
| 参考: 過去問体験ページ（2026-10 公開） | 2026-02 本番の 4 問（三角の綻び、怪しい名前解決、二重の格子、刻まれし証）。ヒント PDF と解説 PDF つき。どれも既存カードにあるので、今回はカードを書いていない | https://www.mod.go.jp/j/approach/defense/cyber/c_contest/previous_exam.html （PDF は `pdf/hint_0N.pdf` と `pdf/explanation_0N.pdf`、N=1〜4） |

公式の「例題」は、運営が VLC になった 2026-02 大会から始まったとみられる。2026-02 の Elliptical と eXclusive OR は既存カード「公式例題 Elliptical / eXclusive OR（防衛省CTF・2026 例題）」にあるので、ここには書いていない。

### U-25 本番に効きそうな発見
- **wrapper が変わった。** U-25 の例題はすべて `FLAG{...}` で、FLAG は大文字。2026-02 の例題はすべて小文字の `flag{...}` だった。ただし U-25 の提出欄のプレースホルダーは `flag(XXX)` なので、本番では問題文に書かれた形式を必ず確認すること。
- U-25 の配点は Web 4、Pwn 4、Forensics 4、Crypto 3、Network 4、Programming 4、Misc 2、OSINT 2 の計 27 問（modccu25.html、2026-11-21 更新）。OSINT と Misc は 2026-02 大会になかった分野。
- U-25 の「Pwn」の例題は、メモリ破壊ではなく Windows exe の strings と Ghidra による解析だった。
- U-25 の各例題には、ヒントが 2 つと、別ページの解答・解説がある。中身は 2026-02 の例題と同じく、1 手か 2 手で解ける入門問題。
- 例題の配布ファイル: packet-capture.pcapng、fibonacci.py、genie.exe、pomeranian.jpg、artworks.zip、sns_posts.zip。どれも `https://c.contest2627.mod.go.jp/example/` の直下にある。中身はダウンロードしていない。

### 読めた URL
- https://www.mod.go.jp/j/approach/defense/cyber/c_contest/modccu25.html （WebFetch は 403。Chrome で読めた）
- https://c.contest2627.mod.go.jp/example/ （WebFetch と Chrome の両方）
- https://c.contest2627.mod.go.jp/example/web-answer.html, network-answer.html, cryptography-answer.html, programming-answer.html, pwn-answer.html, forensics-answer.html, misc-answer.html, osint-answer.html （WebFetch）
- https://c.contest2627.mod.go.jp/example/fibonacci.py （WebFetch）
- https://www.mod.go.jp/j/approach/defense/cyber/c_contest/previous_exam.html （Chrome）
- https://web.archive.org/web/20260326052812/https://cc2026storage.z11.web.core.windows.net/ （Chrome）
- Wayback の公式トップページ: 20230705120836、20240114212208、20241201001215、20251209083043 の各版の index.html（Chrome 内の fetch）
- https://note.com/minimalist_meme/n/n65f64a43d202 （2026 例題 Triple Decodes の参加者による解説）
- https://prtimes.jp/main/html/rd/p/000000086.000096155.html 、https://resemom.jp/article/2026/10/29/88100.html （U-25 の告知。例題の中身はない）

### 読めなかった URL
- https://cc2026storage.z11.web.core.windows.net/ と /index.html （現在 404。Wayback で代用した）
- https://www.mod.go.jp/j/approach/defense/cyber/c_contest/modccu25_archive.html （WebFetch で 403。Chrome でも開いていない）
- previous_exam.html の hint/explanation PDF （開いていない。既存カードと重複するため）
- WebFetch で web.archive.org を開くこと（ツールが拒否した）。curl は権限で拒否された
- Wayback CDX での登録フォーム（spiral-site、qubo）の検索。Internet Archive が一時的に止まっていた
- U-25 の例題「灯台下暗し」など 8 問の、参加者による解説（検索では見つからなかった）

---

## U-25 学生大会の公式例題

### [Web] 灯台下暗し（防衛省CTF 例題・U-25 2026）
- 見分け方: ページ本体だけが対象で、配布物はない。ヒント 1 は「HTML コメントをソースで見よ」、ヒント 2 は「flag が逆順になっている」。
- 解法: ページのソースを表示（Ctrl+U）し、1 行目の HTML コメントを読む。コメントの文字列は逆順になっているので、反転すると `FLAG{...}` が得られる。
- 道具: ブラウザのソース表示、`curl -s URL | head`、`rev` または Python の `s[::-1]`。
- 落とし穴: DevTools の Elements タブでは、DOCTYPE より前のコメントが見えにくいことがある。生のソースを見ること。反転を忘れると、`}...{GALF` の形で見落とす。
- 回答形式: `FLAG{...}`（FLAG は大文字）。中身は英小文字、数字、`_` の leet 表記。大文字小文字を区別する。
- 出典: https://c.contest2627.mod.go.jp/example/web-answer.html

### [Network] 外部へ接続してみた？（防衛省CTF 例題・U-25 2026）
- 見分け方: マルウェアに感染した PC の pcapng があり、「セキュリティデータベース（脅威 DB）に載っているアドレスへの接続」を探す。ヒントは「DNS を表示フィルターで出す」と「16 進でデコード」。
- 解法: Wireshark で `dns` を表示フィルターにかけ、問い合わせ名を一覧にする。不審なドメイン（`youarehacked.com` の配下）を見つける。先頭ラベルの 16 進文字列だけをデコードすると flag になる。解答された IP は AbuseIPDB でも評判を確認できる。
- 道具: Wireshark、`tshark -r packet-capture.pcapng -Y dns -T fields -e dns.qry.name | sort -u`、CyberChef（From Hex）、`xxd -r -p`。
- 落とし穴: ドメイン全体ではなく、先頭のサブドメインだけをデコードすること。応答のレコードではなく、問い合わせ名を見ること。
- 回答形式: `FLAG{...}`。中身は 12 文字で、大文字小文字が混ざった leet 表記。デコード結果の大文字小文字をそのまま使う。
- 出典: https://c.contest2627.mod.go.jp/example/network-answer.html

### [Crypto] ヴィジュネル暗号（防衛省CTF 例題・U-25 2026）
- 見分け方: `XXXX{...}` の形をした暗号文が問題文に直接書かれている（先頭 4 文字が FLAG にずれている）。ヒントは「鍵は英単語 5 文字」と「鍵は果物」。
- 解法: 鍵は lemon（解説では 🍋lemon と書かれ、絵文字は飾り）。英字だけを Vigenère で復号する。英字以外は素通しし、鍵の位置も進めない。大文字小文字はそのまま残す。鍵が不明でも、既知の平文 `FLAG` と暗号文の先頭 4 文字の差から、鍵の先頭 4 文字が出る。
- 道具: CyberChef（Vigenère Decode）、dcode.fr、5 行の Python。
- 落とし穴: 数字、`{`、`_` でも鍵の位置を進めると、文字化けした平文になる（実際に試して確かめた）。大文字に正規化すると大文字小文字の情報が消える。
- 回答形式: `FLAG{...}`。中身は大文字小文字が混ざった leet 表記で、`_` で区切った英文。
- 出典: https://c.contest2627.mod.go.jp/example/cryptography-answer.html 、https://c.contest2627.mod.go.jp/example/

### [Programming] フィボナッチ数（防衛省CTF 例題・U-25 2026）
- 見分け方: 配布の fibonacci.py は、入力した n 個の Fibonacci 数を表示するだけ。問題は「第 50 項までのうち素数のものを取り出し、最後の 2 つを足せ」。ヒントは「SymPy で素数判定」と「flag は 10 桁の数字」。
- 解法: F0〜F49 を生成し、`sympy.isprime` で素数だけを残す。そのうち最も大きい 2 つを足す。
- 道具: Python、SymPy（`isprime`）。
- 落とし穴: 公式は「第 50 項」を F0〜F49 と数える。F1〜F50 で数えると、範囲に素数が増えるかどうかで答えが変わりうる。0 と 1 は素数ではない。和の桁数が 10 桁になるかで検算すること。
- 回答形式: `⟦answer:knowledge/reference/mod-examples.md#1⟧`。
- 出典: https://c.contest2627.mod.go.jp/example/programming-answer.html 、https://c.contest2627.mod.go.jp/example/fibonacci.py

### [Pwn/Rev] ノートパソコンのジーニー（防衛省CTF 例題・U-25 2026）
- 見分け方: Windows の実行ファイル genie.exe で、実行するとパスワードを求められる。不一致のときは「Begone thief！」と出る。ヒントは「strings」と「Ghidra で比較処理を見よ」。分野は Pwn だが、中身は静的なリバースエンジニアリング。
- 解法: strings で平文の文字列を一覧にすると、パスワードの候補と `FLAG{` の断片が見える。Ghidra の Defined Strings から「The treasure is yours」などへの参照をたどり、strcmp の比較相手（パスワード）を確かめる。flag が平文で埋め込まれていれば、その場で読める。正しいパスワードを入れて表示させてもよいが、exe の実行は sandbox の中に限ること。
- 道具: `strings -a`、`strings -el`（UTF-16 の文字列用）、Sysinternals Strings、Ghidra。
- 落とし穴: バッファオーバーフローを探して時間を浪費しやすい。「Begone thief」は失敗した側の分岐。
- 回答形式: `FLAG{...}`。中身は英小文字、数字、`_` の leet 表記。
- 出典: https://c.contest2627.mod.go.jp/example/pwn-answer.html

### [Forensics] かわいい犬の写真（防衛省CTF 例題・U-25 2026）
- 見分け方: pomeranian.jpg の拡張子は jpg だが、ヒントは「マジックバイトを確認」と「属性でファイルを非表示にできる」。
- 解法: `file` か `xxd | head` で先頭を見ると `PK\x03\x04`（zip）。zip として展開すると、中に 2 つのファイルがある。隠し属性の txt に flag が書かれている。
- 道具: `file`、`xxd`、`unzip -l`、`7z l`、`ls -la`、`zipinfo`（属性の確認）。
- 落とし穴: 画像ビューアでは犬の写真しか見えない。Windows のエクスプローラーでは隠しファイルが表示されない。`unzip -l` で一覧を先に見れば、属性に関係なく全ファイルが出る。
- 回答形式: `FLAG{...}`。中身は英数字。
- 出典: https://c.contest2627.mod.go.jp/example/forensics-answer.html

### [Misc] レオナルドダヴィンチの秘密（防衛省CTF 例題・U-25 2026）
- 見分け方: artworks.zip に名画 3 枚（Mona Lisa、Vitruvian Man、The Last Supper）が入っている。ヒントは「画像データに機密を埋め込んだ」と「flag は 3 分割」。
- 解法: 3 枚それぞれから LSB ステガノグラフィーのメッセージを取り出す。Mona Lisa、Vitruvian Man、The Last Supper の順に、区切り文字なしでつなぐ。
- 道具: zsteg（PNG の場合）、stegoveritas、Python と Pillow で R/G/B の LSB を取り出すスクリプト、Aperi'Solve、CyberChef（Extract LSB）。
- 落とし穴: 画像を変換、縮小、再保存すると LSB が壊れる。原本をそのまま使うこと。つなぐ順は年代順でも名前順でもなく、公式が示す順。断片の 1 つだけが `FLAG{` を含むので、それを先頭に置いて検算する。
- 回答形式: `FLAG{...}`。中身は大文字小文字が混ざった leet 表記。断片の間に区切りはない。
- 出典: https://c.contest2627.mod.go.jp/example/misc-answer.html

### [OSINT] フライトトラッキング（防衛省CTF 例題・U-25 2026）
- 見分け方: sns_posts.zip に、空港で撮ったとみられる写真 2 枚と、それぞれの投稿時刻が入っている。「便名を特定せよ」という問題。
- 解法: 2 枚を逆画像検索にかけ、出発空港と到着空港を特定する。投稿時刻から出発時刻の範囲を決める。公開フライト DB（解説では flightera.net。flightradar24 の履歴なども使える）で、路線と時間帯から便を絞る。公式解説の例は東京羽田（RJTT）発シンガポール行きだった。
- 道具: Google レンズ、Bing、Yandex の画像検索、flightera.net、flightradar24、EXIF（`exiftool`）。
- 落とし穴: 時刻を出発地か到着地のタイムゾーンにそろえないと、候補を誤る。投稿時刻は撮影時刻と違うことがある。日付をまたぐ便に注意する。共同運航便（コードシェア）は同じ機体に複数の便名がつくので、運航会社の便名を選ぶ。
- 回答形式: `FLAG{...}`。中身は航空会社の IATA 2 文字コードと便番号で、英大文字、区切りなし（例: `⟦answer:knowledge/reference/mod-examples.md#2⟧` の形）。
- 出典: https://c.contest2627.mod.go.jp/example/osint-answer.html

## 2026-02 大会の公式例題（既存カードがある Elliptical と eXclusive OR は除く）

### [Web] 頭隠して尻隠さず（防衛省CTF 例題・2026）
- 見分け方: 「このサイトから flag を探せ」とだけ書かれている。ヒントは robots.txt と HTML コメント。
- 解法: `/robots.txt` の Disallow に、隠したいパス（`/secret/flag/index.html`）が書かれている。そこを開き、ソースの HTML コメントを読む。
- 道具: ブラウザ、`curl -s https://host/robots.txt`。
- 落とし穴: `Disallow: /` と `/admin` は目くらまし。最も具体的なパスを開く。見えている本文ではなく、ソースのコメントを見ること。
- 回答形式: `flag{...}`（小文字の flag）。中身は英字の CamelCase で、大文字小文字を区別する。
- 出典: https://web.archive.org/web/20260326052812/https://cc2026storage.z11.web.core.windows.net/

### [Network] hop! hop! hop!（防衛省CTF 例題・2026）
- 見分け方: email.eml が配布され、「メールが届くまでに経由した 3 番目のメールサーバの IP」を問う。
- 解法: Received ヘッダーを下から上に読む（下が古い）。5 つの Received を時系列に並べ、3 番目に受け取ったホストを特定する。そのホストの IP は、次の hop の `from <host> ([IP])` に書かれている。
- 道具: テキストエディタ、`grep -n '^Received' email.eml`、Python の `email` モジュール、Google Admin Toolbox の Messageheader。
- 落とし穴: 上から数えると逆になる。`by` のホスト名と、`from` の括弧内の IP の対応を取り違えやすい。日時で並べて確かめること。
- 回答形式: `⟦answer:knowledge/reference/mod-examples.md#3⟧`。
- 出典: https://web.archive.org/web/20260326052812/https://cc2026storage.z11.web.core.windows.net/

### [Network] SS（防衛省CTF 例題・2026）
- 見分け方: nmap.pcap に TCP ポートスキャンが記録されている。「開いているポートを小さい順にカンマ区切りで」と問う。ヒントは「SYN スキャン」。
- 解法: SYN スキャンは 3-way handshake を完了しないので、標的からの SYN/ACK を数える。Wireshark のフィルターは `ip.src==<標的> && tcp.flags.syn==1 && tcp.flags.ack==1`。送信元ポートを一意にして昇順に並べる。
- 道具: Wireshark、`tshark -r nmap.pcap -Y 'tcp.flags.syn==1 && tcp.flags.ack==1' -T fields -e tcp.srcport | sort -nu | paste -sd,`。
- 落とし穴: 確立したセッションを探しても見つからない。RST/ACK は閉じたポートを示す。標的の IP を取り違えないこと。
- 回答形式: `⟦answer:knowledge/reference/mod-examples.md#4⟧`。昇順で、カンマのあとに空白を入れない。
- 出典: https://web.archive.org/web/20260326052812/https://cc2026storage.z11.web.core.windows.net/

### [Crypto] Triple Decodes（防衛省CTF 例題・2026）
- 見分け方: 長い 16 進文字列が渡される。ヒントは「全体が ASCII の Hex」と「3 つのパートがそれぞれ URL エンコード、HTML 文字参照、Base64」。
- 解法: Hex をデコードすると、`%xx...`、`&#NNN;...&lowbar;...`、末尾の Base64 の 3 つがつながった文字列になる。それぞれをデコードしてつなぐ。
- 道具: `xxd -r -p`、CyberChef（From Hex、URL Decode、From HTML Entity、From Base64）、Python の `urllib.parse.unquote` と `html.unescape`。
- 落とし穴: `&lowbar;` のような名前つきの実体参照は、古いツールでは変換されない（`_` になる）。Base64 の末尾に改行（`Cg==`）が入るので、取り除くこと。パートの境目を手で切り出す。
- 回答形式: `flag{...}`。中身は英小文字、数字、`_` の leet 表記。
- 出典: https://web.archive.org/web/20260326052812/https://cc2026storage.z11.web.core.windows.net/ 、https://note.com/minimalist_meme/n/n65f64a43d202

### [Programming] 何回ループする？（防衛省CTF 例題・2026）
- 見分け方: prime.py を実行すると、2〜1000 の素数が出る。「出力の 64 番目と、このコードから推測される 256 番目を足せ」という問題。ヒントは「256 番目は 2000 以下」。
- 解法: 出力が素数列だと見抜く。1000 以下の素数は 168 個しかないので、上限を広げるか `sympy.prime(n)` で n 番目の素数を求める。2 つを足す。
- 道具: Python、`sympy.prime`、`sympy.primerange`。
- 落とし穴: 配布コードの出力だけでは 256 番目に届かない。1 始まりで数えること（2 が 1 番目）。
- 回答形式: `⟦answer:knowledge/reference/mod-examples.md#5⟧`。
- 出典: https://web.archive.org/web/20260326052812/https://cc2026storage.z11.web.core.windows.net/

### [Programming] Double（防衛省CTF 例題・2026）
- 見分け方: 仕様どおりのプログラムを書き、出力を答える問題。仕様は、引数 2 つの MD5（hex）を取り、第 1 引数のハッシュの各文字と第 2 引数のハッシュの各文字の全組み合わせ（2 重ループ）で、両方が数字なら XOR し、その合計を 10 進で出すもの。
- 解法: `A=md5(a).hexdigest(); B=md5(b).hexdigest(); sum(int(x)^int(y) for x in A for y in B if x.isdigit() and y.isdigit())`。
- 道具: Python の hashlib。ヒント 1 に両引数の MD5 が書かれているので、それと照合して検算する。
- 落とし穴: 同じ位置どうし（zip）ではなく、全組み合わせ（直積）を取る。hex の a〜f は数字ではない。引数の末尾に改行を入れてハッシュしないこと（`echo -n`）。
- 回答形式: `⟦answer:knowledge/reference/mod-examples.md#6⟧`。
- 出典: https://web.archive.org/web/20260326052812/https://cc2026storage.z11.web.core.windows.net/

### [Pwn] 猫 > ワン!（防衛省CTF 例題・2026）
- 見分け方: x86-64 ELF の meow で、ヒントにソースがある。`char say[8]="woof"` と `char buf[0x10]` があり、`gets(buf)` を呼んだあと `strcmp(say,"meow")==0` なら flag を出す。
- 解法: objdump では buf が `rbp-0x20`、say が `rbp-0x8` にあり、差は 0x18 = 24 バイト。`'a'*24 + 'meow'` を送ると say が上書きされ、比較が通る。flag はグローバル配列なので `strings ./meow` でも見える（公式の解説も触れている）。
- 道具: `objdump -d -M intel`、`strings`、`python3 -c "print('a'*24+'meow')" | ./meow`（sandbox の中で）、pwntools。
- 落とし穴: ソースの宣言順から推した位置ではなく、逆アセンブルの実際のオフセットを使う。gets は NUL を末尾につけるので、"meow\0" として比較が通る。リモートの問題ではバイナリ内の flag がダミーのことがある。
- 回答形式: `flag{...}`。中身は大文字小文字が混ざった leet 表記。
- 出典: https://web.archive.org/web/20260326052812/https://cc2026storage.z11.web.core.windows.net/

### [Forensics] 弱いパスワード（防衛省CTF 例題・2026）
- 見分け方: ftp.pcap に、FTP への辞書攻撃（大量の USER/PASS）が記録されている。「攻撃者が見つけたパスワードを答えよ」という問題。ヒントは「成功時は 230」。
- 解法: `ftp.response.code == 230` で絞ると、成功は 1 回だけ。その直前の `PASS` コマンドの引数が答え。
- 道具: Wireshark（Follow TCP Stream）、`tshark -r ftp.pcap -Y 'ftp.request.command==PASS || ftp.response.code==230' -T fields -e frame.number -e ftp.request.arg -e ftp.response.code`。
- 落とし穴: 同時に並行している複数のセッションでは、「直前のパケット」が別のストリームのものになることがある。`tcp.stream` を合わせること。530 が失敗。
- 回答形式: `⟦answer:knowledge/reference/mod-examples.md#7⟧`。パスワードは送られた文字列のまま（例題では英小文字）。
- 出典: https://web.archive.org/web/20260326052812/https://cc2026storage.z11.web.core.windows.net/
