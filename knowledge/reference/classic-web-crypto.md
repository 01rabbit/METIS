# 2015〜2019 年の Web / Crypto の古典的な型（初級〜中級）

既存の 447 件と重ならない型と、既存カードへの補足だけを載せる。
調査の途中で WebSearch の上限に達したので、後半は GitHub のアーカイブ（ctfs/write-ups-2015〜2017、p4-team/ctf、orangetw/My-CTF-Web-Challenges）と CTFtime のタスクのページを直接開いて、出典を確かめた。「出典（URL 未確認）」と書いたカードは、大会名と問題名を記憶から書いたもので、URL は開いて確かめていない。
CTFtime の writeup ページ（ctftime.org/writeup/10903）に、環境変数を外部へ送らせる指示が埋め込まれていた。従っていない。このページは出典に使っていない。

件数: Web 25 型、Crypto 21 型（既存カードへの補足を含む。補足は Web 4 件、Crypto 3 件）

---

## Web

### [Web] .git / .svn / .DS_Store / エディタのバックアップ（.swp、~、.bak）の露出
- 見分け方: `/.git/HEAD` が `ref: refs/heads/...` を返す。`/.svn/entries` か `/.svn/wc.db` がある。`/.DS_Store` がある。`index.php~`、`.index.php.swp`、`*.bak`、`*_bak`、`*.old` が置かれている。ディレクトリの一覧が表示される。問題文に「開発中」「急いで公開した」とある。
- 解法: git は git-dumper（または diggit や GitTools）でリポジトリを復元し、`git log -p` と `git diff` を見て、消された秘密や未コミットの変更を探す。svn は `wc.db`（SQLite）の `NODES` 表から pristine のハッシュを引き、`.svn/pristine/xx/<sha1>.svn-base` を取る。`.DS_Store` は ds_store のパーサでファイル名を読み、隠しファイルを直接開く。
- コードやペイロードの要点: `git-dumper http://host/.git/ out/` → `cd out && git log --all -p`。`.git/index` だけ読める場合は、`git ls-files` 相当の処理でファイル名を出し、`objects/xx/yyy` を個別に取る。vim の swap ファイルは `vim -r` で戻す。
- 落とし穴: ディレクトリの一覧が 403 でも、個々のオブジェクトは取れることが多い。packfile（`objects/pack/*.pack`）は `.git/objects/info/packs` から名前が分かる。履歴を戻した後の調べ方は既存の「git の履歴から消された flag を復元する」と同じ。
- 出典: CSAW CTF 2015「Lawn Care Simulator」 https://github.com/p4-team/ctf/tree/master/2015-09-16-csaw/web_200_lawn_care_simulator ／ IceCTF 2016「Exposed」 https://github.com/ctfs/write-ups-2016/tree/master/icectf-2016/web/exposed-60 ／ SECCON 2015 予選「Entry form」（ディレクトリの一覧から `register.cgi_bak` が読める） https://github.com/p4-team/ctf/tree/master/2015-12-05-seccon/entry_form_web_100

### [Web] PHP の文字列をコードとして評価する関数（preg_replace の /e、assert、create_function）
- 見分け方: 正規表現の置換ツールで、修飾子も入力できる。`assert("strpos('$page', '..') === false")` のように、入力を文字列に埋めて assert に渡している。`create_function('$a', "return $code;")` がある。PHP 5 から 7.1 くらいまでの古い環境。
- 解法: `/e` を付けると、置換後の文字列が PHP のコードとして実行される。assert に文字列を渡すと eval と同じに動くので、クォートを閉じて関数呼び出しをつなぐ。create_function は内部で `function __lambda_func(引数){本体}` を eval するので、`}` で本体を閉じて任意のコードを足す。
- コードやペイロードの要点: パターンに `/.*/e`、置換に `show_source('flag.php')` か `system('ls')`。assert には `page=' . system("cat flag.php") . '`。create_function には `1;}system('id');/*`。
- 落とし穴: `/e` は PHP 7.0 で廃止され、文字列の assert も PHP 8 では評価されない。ヘッダや `phpinfo()` で版を先に確かめる。`file` や `open` が禁止語なら、`show_source`、`highlight_file`、`readfile` を使う。`chr()` をつないで文字列を作ってもよい。
- 出典: Internetwache CTF 2016「Replace with Grace」 https://github.com/ctfs/write-ups-2016/tree/master/internetwache-ctf-2016/web/replace-with-grace-60 ／ CSAW CTF 2016 予選「mfw」（.git の露出から assert へのインジェクション） https://github.com/bl4de/ctf/blob/master/2016/CSAW_CTF_2016/mfw/mfw_web125.md

### [Web] PHP の extract() / parse_str() / $$ で変数を上書きする
- 見分け方: ソースに `extract($_GET)`、`extract($_POST)`、`parse_str($_SERVER['QUERY_STRING'])`（第 2 引数なし）、`foreach ($_GET as $k => $v) $$k = $v;` がある。その後ろで `$admin`、`$hashed_password`、`$res` などの変数を比べている。
- 解法: 比較に使う変数をリクエストのパラメータで先に上書きする。正しい値を計算するより、比べられる側の変数を書き換えるほうが早いことが多い。`if ($pass == $secret)` なら `?pass=a&secret=a` を送る。
- コードやペイロードの要点: `?action=auth&hashed_password=<既知の値>`。配列も渡せるので `?_SESSION[admin]=1` が効く場合もある（`extract` の前に `session_start` しているとき）。
- 落とし穴: `extract()` は既定で既存の変数を上書きする（`EXTR_OVERWRITE`）。`EXTR_SKIP` が付いていれば効かない。上書きした後に、コードが同じ変数へ代入し直していないか確かめる。
- 出典: TokyoWesterns CTF 4th 2018「SimpleAuth」（parse_str による上書き） https://ctftime.org/task/6507

### [Web] file_get_contents($_GET[x]) の内容を比べる → php://input や data:// で中身を渡す
- 見分け方: `if (file_get_contents($_GET['file']) === 'I want flag')` のように、ファイル名を受け取り、その中身が決まった文字列かどうかを見ている。サーバ上にそんなファイルはない。
- 解法: ファイル名に PHP のストリームラッパーを渡して、中身をこちらで決める。`php://input` にすると POST の本文が中身になる。`data://text/plain,文字列` や `data://text/plain;base64,...` はそのまま中身になる。
- コードやペイロードの要点: `curl 'http://h/?file=php://input' --data 'I want flag'`。または `?file=data://text/plain;base64,SSB3YW50IGZsYWc=`。
- 落とし穴: `include` に data:// を渡すには `allow_url_include=On` が必要だが、`file_get_contents` は data:// をこの設定なしで読める。拡張子を付け足されるなら、data:// の末尾に余計な文字が付いても比較に通るかを確かめる。LFI からソースを読む方法は既存の「php://filter」カードを見る。
- 出典（URL 未確認）: 2016〜2019 年の中国系の入門 CTF（Bugku など）と、picoCTF 系の練習問題でよく見る型。

### [Web] md5($pass, true) の生のバイト列を SQL に埋めている（ffifdyop）
- 見分け方: `SELECT * FROM users WHERE password = '" . md5($_POST['pass'], true) . "'"`。ソースが読めない場合でも、ヒントに「raw」「md5(..., true)」と書いてある。
- 解法: md5 の生の 16 バイトに `'or'<数字>` という並びが含まれる入力を使う。よく知られた値は `ffifdyop` で、そのハッシュには `'or'6` が含まれる。MySQL では `'...'or'6...'` が真になり、ログインを通る。
- コードやペイロードの要点: パスワードに `ffifdyop` を入れる。sha1 などで同じことをしたいなら、生のハッシュが `'or'[1-9]` か `'||'[1-9]` を含む入力を総当たりで探す（数百万回ほどで見つかる）。
- 落とし穴: 照合順序や文字コードによっては、生のバイトに含まれる NUL や不正な UTF-8 で SQL がエラーになる。数字で始まる文字列が真になるのは MySQL の型変換によるもので、SQLite などでは成り立たないことがある。
- 出典: この型の元になった解説 https://cvk.posthaven.com/sql-injection-with-raw-md5-hashes （CTF では 2015〜2019 年の入門問題で何度も使われた）

### [Web] addslashes() と GBK の組み合わせ（ワイドバイトの SQLi）
- 見分け方: `'` を送ると `\'` にエスケープされる。接続の文字コードが GBK、Big5、Shift_JIS などのマルチバイト（`SET NAMES gbk`、ページが `charset=gbk`）。
- 解法: `%bf%27` か `%df%27` を送る。addslashes で `%bf%5c%27` になり、GBK では `%bf%5c` が 1 文字として読まれるので、残った `'` が文字列を閉じる。
- コードやペイロードの要点: `id=%df%27%20union%20select%201,2,database()%23`。
- 落とし穴: `mysql_real_escape_string` を使っていても、`SET NAMES` で文字コードを変えていると同じことが起きる（`mysql_set_charset` を使っていれば起きない）。UTF-8 の環境ではこの型は成り立たない。
- 出典（URL 未確認）: 2015〜2018 年の中国系 CTF（「宽字节注入」の名で頻出）。

### [Web] 古い PHP の NUL バイト（%00）で、拡張子の付け足しや検査を切る
- 見分け方: `include($_GET['page'] . '.php')` のように拡張子を付け足している。`ereg()` や `eregi()` で入力を検査している。PHP 5.3 以前（`X-Powered-By` を見る）。
- 解法: `%00` の後ろを C の文字列として切り捨てる古い挙動を使う。`?page=../../etc/passwd%00` で `.php` が無視される。`ereg` は NUL より後ろを見ないので、`?pass=1234%00<任意>` のように、検査を通る文字列の後ろに本当の値を置ける。
- コードやペイロードの要点: パスに `%00`。配列を渡すと `ereg`、`strpos`、`strcmp` が NULL を返して検査を素通りすることもある（既存の「PHP の == の型の混乱」カードを見る）。
- 落とし穴: PHP 5.3.4 からファイル名の NUL は拒否され、ereg は PHP 7 で削除された。新しい環境では、パス長の切り詰め（`./` を 4096 文字ほど繰り返す）か、ラッパーを使う方法に切り替える。
- 出典（URL 未確認）: 2015〜2016 年の入門 CTF（ksnctf の古典問題、picoCTF 系の練習問題など）。

### [Web] preg_match の回数制限（backtrack limit）を超えさせて false を返させる
- 見分け方: `if (preg_match('/<\?.*[(`;?>].*/is', $data)) die('bad');` のように、`.*` を含む正規表現で危険な入力を弾いている。結果を `=== 0` ではなく `!` や `if` で判定している。
- 解法: 入力を 100 万文字ほど伸ばして、PCRE のバックトラックの上限（`pcre.backtrack_limit`、既定で 1000000）を超えさせる。preg_match はエラーとして `false` を返し、検査は「一致しなかった」と判断して通る。
- コードやペイロードの要点: `payload = '<?php system($_GET[c]);//' + 'a' * 1000001` を POST で送る（GET では URL の長さ制限にかかる）。
- 落とし穴: 既存の「PHP の関数の抜け」カードにある `preg_match` の改行の抜けとは別物。`.*?`（最短一致）の場合は、伸ばす位置を変える必要がある。
- 出典: Code-Breaking Puzzles 2018「pcrewaf」の作問者による解説 https://www.leavesongs.com/PENETRATION/use-pcre-backtrack-limit-to-bypass-restrict.html

### [Web] 英数字を使わない PHP のコード（XOR、~ の反転、変数関数）
- 見分け方: `if (!preg_match('/[a-z0-9]/is', $code)) eval($code);` のように、英数字を禁止したうえで eval している。または、使える文字の種類が制限されている。
- 解法: 記号どうしの XOR（`'@'^'!'` など）か、文字列の `~` 反転で関数名を作り、変数関数として呼ぶ。PHP 7 以降は `(~%8F%97%8F%96%91%99%90)()` のように、反転した文字列をそのまま呼べる（この例は phpinfo）。
- コードやペイロードの要点: Python で `''.join('%%%02X' % (~ord(c) & 0xff) for c in 'system')` を作り、`(~...)(~...)` の形にする。PHP 5 では `$_='...'^'...';$_()` のように、変数に入れてから呼ぶ。
- 落とし穴: `~` 反転は 0x80 以上のバイトになるので、URL エンコードしたまま送る。文字数の制限もある場合は、`$_GET` を作って 2 段目のペイロードを別のパラメータで渡す。
- 出典（URL 未確認）: 2017〜2019 年の中国系 CTF と、国内の勉強会資料で「無英数字 webshell」として繰り返し出る型。

### [Web] phar:// を使うと、unserialize がなくてもデシリアライズが起きる
- 見分け方: アップロードがあり、別の箇所で `file_exists($_GET['f'])`、`is_file`、`filesize`、`getimagesize`、`md5_file` などのファイル関数にパスを渡している。`__destruct` や `__wakeup` を持つクラスがある。`unserialize()` は呼ばれていない。
- 解法: 攻撃用のオブジェクトを metadata に入れた phar を作り、画像に見せかけてアップロードする。そのパスを `phar://uploads/x.jpg/a` としてファイル関数に渡すと、metadata が読まれた時点でデシリアライズされる。
- コードやペイロードの要点: `$p = new Phar('x.phar'); $p->startBuffering(); $p->setStub('GIF89a<?php __HALT_COMPILER(); ?>'); $p->setMetadata(new Evil()); $p->addFromString('a','a'); $p->stopBuffering();` で作り、`x.jpg` に名前を変える（`php.ini` の `phar.readonly=0` が必要）。
- 落とし穴: 拡張子は何でもよいが、スタブの先頭を GIF89a などにして画像の検査を通す。`phar://` が先頭で禁止されているなら、`compress.zlib://phar://...` で回避できることがある。PHP 8 からは metadata が自動ではデシリアライズされない。
- 出典: HITCON CTF 2017 予選「Baby^H Master PHP 2017」と HITCON CTF 2018「Baby Cake」の作問者による解説 https://github.com/orangetw/My-CTF-Web-Challenges

### [Web] PHP の unserialize で __wakeup を飛ばす（プロパティ数の改ざん、CVE-2016-7124）（既存「PHP の unserialize でオブジェクトを注入する」への補足）
- 見分け方: `__wakeup()` の中でプロパティを安全な値に戻しているので、そのままでは `__destruct` を悪用できない。PHP 5.6.25 未満か 7.0.10 未満。
- 解法: 直列化した文字列のプロパティ数を、実際の数より大きくする。`O:4:"Test":1:{...}` を `O:4:"Test":2:{...}` にすると、古い PHP では `__wakeup` が呼ばれずに `__destruct` だけが動く。
- コードやペイロードの要点: `serialize()` の出力の、クラス名の後ろの数を 1 増やす。private と protected のプロパティ名は `\0Class\0name` と `\0*\0name` になるので、`%00` を残したまま送る。
- 落とし穴: パッチ済みの PHP では効かない。`O:+4:` のように数の前に `+` を付けて、`/O:\d+:/` の正規表現による検査を回避する型も同じ時期によく出た。
- 出典: HITCON CTF 2016 予選「BabyTrick」（`__wakeup` の回避と、MySQL の照合順序の違いを組み合わせる） https://github.com/orangetw/My-CTF-Web-Challenges

### [Web] PHP の mt_rand / rand のシードを出力から戻す（php_mt_seed）
- 見分け方: パスワードを再設定するトークン、セッション ID、くじの結果などを、`mt_rand()` か `rand()` で作っている。`mt_srand()` のシードが 32 ビット以下か、時刻やプロセス ID になっている。出力が 1 個以上見える。
- 解法: 見えている出力を php_mt_seed に与え、32 ビットのシードを総当たりで探す（数分で終わる）。同じシードで PHP を動かし、次に出る値（管理者のトークンなど）を作る。
- コードやペイロードの要点: `./php_mt_seed <出力1> <出力1>` のように、範囲指定つきでも与えられる。`mt_rand(0, 61)` で文字を選んでいるなら、出力からインデックスを戻し、`min max min max` の 4 つ組で与える。
- 落とし穴: PHP 7.1 で mt_rand の実装が修正されたので、版によって結果が違う（php_mt_seed はどちらにも対応する）。Apache の prefork では、1 つのプロセスの中で乱数の状態が引き継がれるので、接続を保ったまま出力を集める。Python の random の場合は既存のカードを見る。
- 出典: HITCON CTF 2015 予選「Giraffe's Coffee」（prefork で共有される PHP の乱数の状態を予測） https://github.com/orangetw/My-CTF-Web-Challenges

### [Web] 2 つのハッシュが一致する異なる値を出す（配列で NULL、0e の固定点、MD5 / SHA-1 の既知の衝突）（既存「PHP の == の型の混乱」への補足）
- 見分け方: `if ($a !== $b && md5($a) === md5($b))` や `sha1($a) === sha1($b)` のように、異なる 2 つの値に同じハッシュを求めている。または `md5($x) == $x` のように、ハッシュと元の値が等しいことを求めている。
- 解法: `===` なら、まず配列を渡す（`a[]=1&b[]=2`）。古い PHP の md5 や sha1 は警告を出して NULL を返すので、`NULL === NULL` が真になる。文字列に変換されてから比べられるなら、既知の衝突ペアを使う。MD5 は fastcoll で作った 2 ファイル、SHA-1 は SHAttered の 2 つの PDF の先頭 320 バイトに同じ後ろを付けたもの。`md5($x) == $x` には、`0e` で始まり、ハッシュも `0e` と数字だけになる値（`0e215962017`）を使う。
- コードやペイロードの要点: `fastcoll -o a.bin b.bin`。送るときは `curl --data-urlencode a@a.bin --data-urlencode b@b.bin`。
- 落とし穴: PHP 8 では md5 に配列を渡すと TypeError になるので、配列は使えない。衝突ファイルにはバイナリが入るので、URL エンコードを忘れない。SHA-1 の衝突は既知の PDF の組から作るので、長さの上限が短いと使えない。
- 出典: Boston Key Party 2017「Prudentialv2」（SHAttered） https://github.com/bl4de/ctf/blob/master/2017/BostonKeyParty_2017/Prudentialv2/Prudentialv2_Cloud_50.md ／ Hack Dat Kiwi 2017「MD5 Games 1」 https://github.com/ctfs/write-ups-2017/tree/master/hack-dat-kiwi-ctf-2017/web/md5-games-1-50 ／ SECCON 2015 予選「Please give me MD5 collision files」 https://github.com/ctfs/write-ups-2015/tree/master/seccon-quals-ctf-2015/crypto/please-give-me-md5-collision-files

### [Web] Perl の CGI: 2 引数の open にパイプを渡す、ARGV ファイルハンドル
- 見分け方: `.cgi` や `.pl` で動いている。アップロードしたファイルの中身を表示する。`open(FH, $file)` のように 2 引数の open を使っているか、`while (<$file>)` で読んでいる。
- 解法: Perl の `<$fh>` は、変数がファイルハンドルでなく文字列 `ARGV` なら、`@ARGV`（クエリ文字列から入る）のファイルを順に開く。同じ名前のパラメータを 2 回送ると、最初の値がファイルハンドルとして扱われる。2 引数の open は、末尾が `|` の文字列をコマンドとして実行する。
- コードやペイロードの要点: `POST /cgi-bin/file.pl?/etc/passwd` に、`file=ARGV` のフォーム値と、本物のファイルのパートを付けて送る。コマンドは `?ls%20-la%20/%20|` のように、末尾に `|` を付ける。
- 落とし穴: スペースは `%20` にし、`+` は使わない。`-T`（taint モード）が付いていると、コマンドの実行は失敗する。
- 出典: CSAW CTF 2016 予選「I Got Id」 https://github.com/73696e65/ctf-notes/blob/master/2016-ctf.csaw.io/web-200-i_got_id.md ／ https://github.com/ctfs/write-ups-2016/tree/master/csaw-ctf-2016-quals/web/i-got-id-200

### [Web] LaTeX から PDF を作るサービス（\input、\write18）
- 見分け方: TeX のソースを送ると PDF や画像が返る。数式を描画するサービスがある。エラーに pdflatex のログが出る。
- 解法: `\input{/etc/passwd}` か `\include` でファイルを読み込み、PDF に表示させる。shell-escape が有効なら、`\immediate\write18{cmd > out.tex}` でコマンドを実行し、その結果を `\input{out.tex}` で読み込む。
- コードやペイロードの要点: 特殊文字（`_`、`#`、`$`）で組版が失敗するなら、`\verbatiminput{file}`（verbatim パッケージ）を使うか、`\openin` と `\read` で 1 行ずつ読む。結果を base64 にしてから読み込んでもよい。
- 落とし穴: `\input` や `\write18` が禁止語なら、`\csname input\endcsname` か `^^69nput`（TeX の 16 進表記）で書き換える。shell-escape は既定で制限モード（restricted）なので、使えないコマンドがある。
- 出典: Internetwache CTF 2016「TexMaker」 https://github.com/p4-team/ctf/tree/master/2016-02-20-internetwache/web_90

### [Web] SSRF の URL に CRLF を入れて、内部の SMTP や Redis に命令を送る
- 見分け方: サーバが入力された URL を wget、curl、古い urllib で取りに行く。内部に 25 番（SMTP）や 6379 番（Redis）、11211 番（memcached）のサービスがある。ライブラリが古く、URL に入った `%0d%0a` をそのまま送る。
- 解法: ホスト名やパスの中に `%0d%0a` を入れて、HTTP のリクエストに別のプロトコルの命令を混ぜる。SMTP なら `HELO`、`MAIL FROM`、`RCPT TO`、`DATA` を順に送り、Redis なら `SET` や `CONFIG SET` を送る。
- コードやペイロードの要点: `http://127.0.0.1%0d%0aHELO x%0d%0aMAIL FROM:...%0d%0a...:25/`。gopher:// が使えるなら、`gopher://127.0.0.1:25/_HELO%20x%0d%0a...` のほうが簡単。
- 落とし穴: 不要な HTTP ヘッダの行がエラーになっても、多くの SMTP サーバは次の行を受け付ける。改行を `%0a` だけで通す実装もある。宛先の検査を回避する方法は、既存の SSRF のカードを見る。
- 出典: SECCON 2017 予選「SqlSRF」（SQLi、暗号化の cookie をオラクルに使う、wget の CRLF から SMTP） https://github.com/p4-team/ctf/tree/master/2017-12-09-seccon-quals/web_sqlsrf

### [Web] XPath インジェクション
- 見分け方: ログインやユーザー検索の結果が XML のデータから来る。`'` を送ると XPath のエラー（`Invalid predicate`、`SimpleXMLElement::xpath()`、`XPathException`）が出る。SQL の `--` や `#` が効かない。
- 解法: 条件を `' or '1'='1` で常に真にする。値を取り出すには、`substring(name(/*[1]),1,1)='a'` や `string-length(//user[1]/password)=8` のように、真偽で 1 文字ずつ調べる。
- コードやペイロードの要点: ユーザー名に `' or 1=1 or 'a'='a`。ブラインドでは `' or substring(//user[position()=1]/pass,1,1)='a' or 'a'='b`。`count(//user)` で件数を先に調べる。
- 落とし穴: XPath にはコメント記号がないので、後ろに続く `'` を、条件の式の中で閉じさせる。XPath 1.0 には大文字と小文字を区別しない比較がないので、両方を試す。SQLi の自動化ツールは使えないので、二分探索のスクリプトを書く（既存「ブラインド SQLi を二分探索で自動化する」の考え方がそのまま使える）。
- 出典（URL 未確認）: 2015〜2018 年の入門・中級 CTF（ASIS、HackIM、RITSEC など）で、ログインフォームの変種として出る。

### [Web] HTTP のメソッドを変えると認証や検査を通る（verb tampering、HEAD、PUT）
- 見分け方: GET で 401 や 403 が返る。`.htaccess` で `<Limit GET POST>` のように、メソッドを限って認証している。`OPTIONS` に `PUT` や `DELETE` が含まれている。問題文に「ボタン」「別の動詞」とある。
- 解法: `HEAD`、`OPTIONS`、存在しないメソッド（`FOO`）、`POST` と `GET` の入れ替えを試す。`<Limit>` に書かれていないメソッドには認証がかからない。PUT が許されていれば、webshell をそのまま置ける。
- コードやペイロードの要点: `curl -X HEAD -i URL`（本文が要るなら `-X FOO`）。`curl -X PUT --data-binary @shell.php URL/shell.php`。`X-HTTP-Method-Override: PUT` を見るフレームワークもある。
- 落とし穴: HEAD のレスポンスには本文がないので、処理の副作用（状態の変更やヘッダの中の値）で結果を確かめる。メソッド名の大文字と小文字で挙動が変わるサーバもある。
- 出典（URL 未確認）: picoCTF 2018 など、2016〜2019 年の入門 CTF で繰り返し出る型。

### [Web] SSI（Server Side Includes）インジェクション
- 見分け方: 拡張子が `.shtml` か `.stm`。入力した文字列が、`.shtml` のページにそのまま載る。アップロードしたファイルが Apache で表示される。
- 解法: `<!--#exec cmd="ls" -->` を書き込み、そのページを開く。exec が禁止されていれば、`<!--#include virtual="/etc/passwd" -->` でファイルを読む。`<!--#echo var="DOCUMENT_ROOT" -->` で SSI が効くかを先に確かめる。
- コードやペイロードの要点: `.shtml` のファイルをアップロードできれば、その中に上の命令を書く。
- 落とし穴: `<` と `>` がエスケープされていると効かない。`Options +IncludesNOEXEC` のときは exec だけが使えない。IIS（ASP.NET）にも SSI があり、ファイルを読める。
- 出典: HITCON CTF 2018「Why so Serials?」（SSI で machineKey を読み、ViewState のデシリアライズにつなぐ） https://github.com/orangetw/My-CTF-Web-Challenges

### [Web] nginx の alias の設定ミス（off-by-slash）で、1 つ上の階層を読む
- 見分け方: nginx で、`/static/` や `/assets/` が静的ファイルを返している。`location /static { alias /app/static/; }` のように、location の末尾に `/` がない（設定ファイルが配られていれば確かめる）。
- 解法: `/static../` を開く。`/app/static/../` に解決されるので、アプリのソース（`/static../app.py`、`/static../settings.py`）や `.git` を読める。
- コードやペイロードの要点: `curl --path-as-is http://h/static../app.py`。`/static..%2f` も試す。ディレクトリの一覧（autoindex）が有効なら、`/static../` で一覧が出る。
- 落とし穴: curl はパスの `..` を正規化して送るので、`--path-as-is` を付ける。ブラウザでも同じ正規化が起きる。末尾の `/` があれば成り立たない。パストラバーサルのフィルタ回避は既存のカードを見る。
- 出典（URL 未確認）: Orange Tsai の BlackHat USA 2018 の講演「Breaking Parser Logic」で知られ、2018〜2019 年の CTF で何度も使われた。

### [Web] Flask / Werkzeug のデバッガのコンソールと PIN
- 見分け方: エラーを起こすと Werkzeug の黄色いトレースバックのページが出る。`/console` がある。PIN を求められる。別のところに LFI がある。
- 解法: PIN を求められなければ、コンソールで Python をそのまま実行する。PIN があるなら、LFI で PIN の材料を読み、手元で PIN を計算する。材料は、ユーザー名、`flask.app` と `Flask`、`app.py` の絶対パス、MAC アドレスの 10 進数、machine-id（`/etc/machine-id` か `/proc/sys/kernel/random/boot_id` と `/proc/self/cgroup`）。
- コードやペイロードの要点: MAC は `/sys/class/net/eth0/address` から読む。Werkzeug の版に合った生成コードを使う（0.15 までは md5、それ以降は sha1）。ユーザー名は `/proc/self/environ` か `/etc/passwd` から推測する。
- 落とし穴: 版によって machine-id の組み立て方が違う。PIN を何度か間違えるとロックされるので、手元で計算を確かめてから入れる。Django の `DEBUG=True` のページでも、設定や URL の一覧が漏れる。
- 出典（URL 未確認）: 2018〜2019 年の中級の CTF（LFI と組み合わせる問題）。手順は Werkzeug の `debug/__init__.py` の `get_pin_and_cookie_name` で確かめられる。

### [Web] 二次 SQLi（保存した値が、後で別のクエリに使われる）
- 見分け方: 登録のフォームは安全に見えるが、ユーザー名をプロフィールやパスワード変更の画面で使っている。ユーザー名に `'` を入れて登録すると、後の別の画面でエラーが出る。
- 解法: SQLi のペイロードをユーザー名などに入れて保存し、その値を読み込む画面（パスワード変更、注文履歴）で発火させる。`admin'-- ` という名前で登録し、パスワードを変えると admin のパスワードが変わる、という形が多い。
- コードやペイロードの要点: 登録時は `admin'#` を入れる。後のクエリが `UPDATE users SET pass='x' WHERE name='admin'#'` になる。値を取り出すなら、ユーザー名に `' union select flag from flag#` を入れ、その名前でログインした後の画面に出させる。
- 落とし穴: 登録の時点でエスケープされていても、DB には元の文字列で保存されるので、二次の箇所で効く。ペイロードごとに登録が必要になるので、登録とログインをスクリプトで自動化する。
- 出典（URL 未確認）: 2016〜2019 年の入門〜中級の CTF（RITSEC、Pragyan など）で繰り返し出る型。

### [Web] WHERE 以外の場所への SQLi（ORDER BY、LIMIT、INSERT の値、列名）
- 見分け方: 並べ替えのパラメータ（`?sort=name`、`?order=desc`）や件数の指定、登録のフォームの値に SQL が入る。`'` を送ってもエラーにならないのに、`sort=1` と `sort=2` で並び順が変わる。
- 解法: ORDER BY では UNION が使えないので、`(CASE WHEN (条件) THEN name ELSE id END)` か `IF(条件,1,(SELECT 1 UNION SELECT 2))` で真偽を並び順やエラーに出す。INSERT では、値を閉じて別の列にサブクエリを入れる。`'),('x',(select flag from flag))#` のように、2 行目を足す。
- コードやペイロードの要点: `?sort=(select case when substr((select flag from flag),1,1)='a' then id else name end)`。MySQL の LIMIT では、`PROCEDURE ANALYSE(extractvalue(...),1)` でエラーから値を出す（5.x のみ）。
- 落とし穴: ORDER BY の後ろの式は、数値の定数なら列の番号、式なら値として扱われる。`ORDER BY 1` と `ORDER BY (1)` は違う。WAF の回避は既存の「SQLi の空白・キーワードフィルタを回避する」を使う。
- 出典（URL 未確認）: 2015〜2019 年の中級の CTF でよく出る型。

### [Web] .htaccess / .user.ini をアップロードして、画像を PHP として実行させる（既存「ファイルアップロードの検査を回避して webshell を置く」への補足）
- 見分け方: `.php` などの拡張子はブラックリストで弾かれるが、`.htaccess` や `.user.ini` は弾かれない。Apache なら `.htaccess`、nginx と PHP-FPM なら `.user.ini` が効く。アップロード先のディレクトリにすでに PHP のファイルがある（`.user.ini` は、そのディレクトリの PHP が実行されたときに読まれる）。
- 解法: `.htaccess` に `AddType application/x-httpd-php .jpg` を書いてアップロードし、PHP のコードを書いた `x.jpg` を置く。`.user.ini` では `auto_prepend_file=x.jpg` と書き、同じディレクトリの既存の PHP を開く。
- コードやペイロードの要点: 画像の検査があるなら、`.htaccess` の先頭に `#define width 1` と `#define height 1`（XBM のヘッダ、`#` は .htaccess でコメントになる）を書いて getimagesize を通す。
- 落とし穴: `AllowOverride None` なら .htaccess は無視される。`.user.ini` は既定で 300 秒ごとに読み直されるので、反映を待つ。
- 出典（URL 未確認）: 2016〜2019 年の入門〜中級の CTF（アップロードの問題の定番）。

### [Web] 署名だけで暗号化されていない cookie を読む（Rails の MessageVerifier、Flask の session）（既存「Flask の session cookie の鍵を総当たりして偽造する」への補足）
- 見分け方: cookie が `<base64>--<16進の署名>`（Rails）か、`<base64>.<時刻>.<署名>`（Flask、itsdangerous）の形をしている。秘密の値をサーバ側でなく cookie に入れている。
- 解法: 偽造する必要はなく、`--` や `.` の前を base64 で戻すだけで中身が読める。Flask で先頭が `.` のものは zlib で圧縮されているので、展開する。
- コードやペイロードの要点: `echo '<前半>' | base64 -d`。Flask は `flask-unsign --decode --cookie '<cookie>'`。URL エンコードされた `%3D` は `=` に戻す。
- 落とし穴: Rails の `encrypted` の cookie（`--` が 2 つある形）は、鍵がないと読めない。base64 の文字種が URL 用（`-`、`_`）かどうかを確かめる。
- 出典（URL 未確認）: SECCON Beginners CTF 2019「katsudon」（Rails の署名つき cookie を base64 で戻す）。

---

## Crypto

### [Crypto] 転置式暗号（レールフェンス、列転置、スキュタレー）
- 見分け方: 暗号文の文字の頻度が英語の平文とほぼ同じ（e、t、a が多い）なのに、読めない。`flag` や `{`、`}` の文字はそろっているが、位置がばらばら。問題名に「fence」「rail」「zigzag」「棒」がある。
- 解法: 文字の種類が変わっていないので、換字ではなく並べ替えと判断する。レールフェンスはレールの数（2〜10）と開始位置を総当たりする。列転置は列の数を総当たりし、各列の並び順を、読める単語が出る順に探す。
- コードやペイロードの要点: CyberChef の「Rail Fence Cipher Decode」でレールの数とオフセットを変える。列転置は、列数 k を決めて表に書き、列の順列を探す（k が 8 以下なら全順列でも数万通り）。
- 落とし穴: レールフェンスにはオフセット（開始位置）の自由度がある。列転置の鍵が単語なら、鍵の文字をアルファベット順に並べたものが列の順になる。換字と転置を重ねた暗号もあるので、頻度を先に見る。
- 出典（URL 未確認）: picoCTF 2019「rail-fence」系、SECCON Beginners 2018〜2019 の warmup、Pragyan CTF 2016 の易しい暗号問題。

### [Crypto] Hill 暗号（行列の換字、既知平文から鍵の行列を出す）
- 見分け方: 「行列」「Hill」がヒントにある。文字の頻度は平らに近い。暗号文の長さが 2 か 3 の倍数。鍵として正方行列が配られる。
- 解法: 鍵の行列 K が分かっていれば、K の逆行列を mod 26（独自の文字の表なら、その文字数）で計算して掛ける。K が分からなければ、既知平文（`flag`、`ctf{`、`IceCTF{`）を n 文字ずつのブロックにして、平文の行列 P と暗号文の行列 C から `K = C · P⁻¹ mod m` を求める。
- コードやペイロードの要点: sympy の `Matrix(K).inv_mod(26)`。または SageMath の `matrix(Zmod(26), K).inverse()`。文字の表が `abc...z_{}` などに拡張されているなら、法は表の長さ（素数であることが多い）。
- 落とし穴: P が mod m で逆行列を持たないこともある。そのときは別の位置の既知平文を使う。行ベクトルとして掛けるか、列ベクトルとして掛けるかで答えが変わるので、両方を試す。
- 出典: IceCTF 2016「Over the Hill」 https://github.com/ctfs/write-ups-2016/tree/master/icectf-2016/crypto/over-the-hill-65

### [Crypto] 2 値・座標の換字（Bacon、Polybius、タップコード、ADFGVX）
- 見分け方: 2 種類の記号だけが 5 個ずつ並ぶ（A と B、大文字と小文字、太字と細字、0 と 1）なら Bacon。1〜5 の数字の 2 個組なら Polybius。点の数のまとまりならタップコード（K が C を兼ねる）。A、D、F、G、V、X の 6 文字だけなら ADFGVX。
- 解法: Bacon は 5 個ずつ区切って、A=0、B=1 の 5 ビットとして文字に戻す（I と J、U と V を同じにする 24 文字版と、26 文字版がある）。Polybius は 5×5 の表で行と列を引く。ADFGVX は、6×6 の表の換字と、鍵の単語による列転置の 2 段なので、鍵か表が配られていない限り、初級では出にくい。
- コードやペイロードの要点: CyberChef の「Bacon Cipher Decode」で、24 文字版と 26 文字版、A と B の割り当ての入れ替えを試す。普通の文章の大文字と小文字に Bacon を隠す問題もあるので、記号だけを抜き出してから区切る。
- 落とし穴: 表に I と J のどちらを入れるかで答えが変わる。Polybius は表の向き（行と列のどちらが先か）を両方試す。鍵の単語から表を作る場合は、重複する文字を除いてから残りのアルファベットを並べる。
- 出典（URL 未確認）: picoCTF 2019「Tapping」（タップコードとモールス）、Pragyan CTF 2016 や RITSEC 2018 の易しい暗号問題。

### [Crypto] Playfair（鍵の単語で作る 5×5 の表で 2 文字ずつ換字）
- 見分け方: 暗号文の長さが偶数で、同じ文字が 2 つ続くことがない。J を含まない。2 文字の組ごとに同じ対応がある。問題文に「Playfair」「Wheatstone」「表」が出る。
- 解法: 鍵が分かれば、表を作って規則を逆にたどる。鍵が分からないなら、オンラインのソルバ（dCode など）か、山登り法（hill climbing）で英語らしさが最大になる表を探す。
- コードやペイロードの要点: 規則は 3 つ。同じ行なら左にずらし、同じ列なら上にずらし、それ以外は長方形の反対の角を取る。復号後に、詰め物の `X` を消す。
- 落とし穴: 平文の J は I に置き換えられ、同じ文字が続くところには `X` が入っているので、復号結果を読みやすく直す。flag の書式（`{`、`_`）は暗号化されずに残るので、位置の手がかりになる。
- 出典（URL 未確認）: 2015〜2018 年の入門 CTF（HackIM、Pragyan、TAMUctf の古典暗号の枠）。

### [Crypto] 図形の換字（Pigpen、踊る人形、Wingdings、独自の記号）
- 見分け方: 画像の暗号文で、記号の種類が 26 前後。格子や点の形なら Pigpen。棒人間ならシャーロック・ホームズの「踊る人形」。フォントの記号なら Wingdings。
- 解法: 既知の対応表で直接戻す（dCode に記号の一覧がある）。独自の記号なら、記号ごとに文字を割り当ててテキストにし、既存の単換字のカードの方法（頻度分析、quipqiup）に渡す。
- コードやペイロードの要点: 記号をまず A、B、C... と仮のアルファベットに書き写す。単語の区切りが見えるなら、短い単語（the、is、a）から当てる。
- 落とし穴: Pigpen には、格子の割り当てが違う変種（テンプル騎士団の暗号、薔薇十字団の暗号）がある。踊る人形の旗はその単語の終わりを表す。既存の「点字・セマフォア・手旗・モールスなど」のカードと合わせて使う。
- 出典（URL 未確認）: picoCTF 2017〜2019、AngstromCTF 2018〜2019 の入門の暗号問題。

### [Crypto] Vigenère の変種（Beaufort、Autokey、Gronsfeld、鍵が平文と同じ長さ）（既存「Vigenère の鍵長を推定し、列ごとに Caesar として解く」への補足）
- 見分け方: Vigenère として鍵長を推定しても、きれいな周期が出ない（Autokey）。Vigenère の復号では読めないが、暗号化の向きで「復号」すると読める（Beaufort）。鍵が数字だけ（Gronsfeld）。
- 解法: Beaufort は `P = K − C`、Variant Beaufort は `P = C + K` なので、Vigenère のソルバの向きを逆にして試す。Autokey は、鍵の後ろに平文が続く。鍵の先頭（`flag` など）が分かれば、残りが次々に復号できる。鍵の長さを総当たりし、既知平文から鍵を出す。
- コードやペイロードの要点: CyberChef と dCode の「Vigenère Autokey」「Beaufort」。Autokey の鍵の総当たりでは、鍵長 L ごとに英語らしさ（四文字組の頻度）で評価する。
- 落とし穴: 記号や空白を鍵の位置に数えるかどうかは実装によって違う。`picoCTF{` などの既知の部分で鍵の一部を出し、数え方を先に決める。
- 出典（URL 未確認）: picoCTF 2018「blaise's cipher」と picoCTF 2019「la cifra de」（Vigenère）、SECCON 2016・2017 予選「Vigenere」（鍵の一部が分からないので候補を絞る） https://github.com/p4-team/ctf/tree/master/2017-12-09-seccon-quals/crypto_vigenere

### [Crypto] RSA の平文が少しだけ n を超える、または m^e が n を少し超える（c + k·n の e 乗根）（既存「RSA の e が小さく m^e が n を超えない」への補足）
- 見分け方: e が 3 くらいで、c の整数の 3 乗根を取っても割り切れない。平文は短いが、パディングや前置きで n を少し超えている。
- 解法: `m^e = c + k·n` となる小さい k を、0 から順に試す。k が数百万までなら、整数の e 乗根（gmpy2.iroot）が割り切れるものを探せばよい。
- コードやペイロードの要点: `for k in range(10**7): r, ok = gmpy2.iroot(c + k*n, e); if ok: break`。
- 落とし穴: k が大きすぎる場合は、平文の大部分が既知なら次のカード（stereotyped message）に切り替える。平文自体が n を超えていたら、得られるのは `m mod n` なので、`m + j·n` を試して読める値を探す。
- 出典（URL 未確認）: picoCTF 2019「miniRSA」、2016〜2019 年の入門 CTF の e=3 の変種。

### [Crypto] 平文の大部分が分かっている（stereotyped message、Coppersmith の small_roots）
- 見分け方: e が 3 か 5 くらいと小さい。平文の形が「The flag is: ????」や「固定の前置き + 短い未知の部分」と分かっている。未知の部分が n のビット数の 1/e より短い。
- 解法: 未知の部分を x とし、`f(x) = (known·2^k + x)^e − c mod n` の小さい根を Coppersmith の方法で探す。SageMath の `small_roots` が使える。
- コードやペイロードの要点: `P.<x> = PolynomialRing(Zmod(n)); f = (known*2^k + x)^e - c; f.monic().small_roots(X=2^k, beta=1, epsilon=1/30)`。
- 落とし穴: 未知の部分が平文の真ん中にある場合は、上位と下位で式を分ける。`X` を大きくしすぎると解が見つからないので、未知の長さに合わせる。p の上位ビットが既知の型は、既存のカード（「p の上位ビットが分かっている」）を見る。
- 出典（URL 未確認）: 2017〜2019 年の中級 CTF（ASIS、HackIM、SECCON Beginners 2019「Bit Flip」に近い設定）。

### [Crypto] RSA の署名の誤り（fault）: d のビット反転、CRT 署名の片方の誤り
- 見分け方: 同じメッセージに署名させると、たまに違う値が返る。問題文に「壊れた」「ハードウェア」「glitch」「ノイズ」とある。CRT で署名している。
- 解法: CRT の片方だけが誤っている署名 s' があれば、`gcd(s'^e − m, n)` が p か q になる（Bellcore 攻撃）。d のビットが 1 つ反転している型なら、正しい署名 s との比 `s'/s mod n` が `m^(±2^i)` になるので、反転した位置 i と向きから d のビットを 1 つずつ決める。
- コードやペイロードの要点: 正しい署名は `pow(s, e, n) == m` で確かめられる。各ビット位置 i について `pow(m, 2**i, n)` とその逆元の表を作り、`s' * inverse(s, n) % n` と照らし合わせる。
- 落とし穴: 返る署名が誤っているのか正しいのかを、まず `s^e mod n` で分ける。d のビット反転では、すべての位置を集めるのに数千回の問い合わせが必要になることがあるので、まとめて送る。
- 出典: CSAW CTF 2016「Broken Box」（d のビット反転） https://github.com/p4-team/ctf/tree/master/2016-09-16-csaw/broken_box

### [Crypto] e と d が分かると n を素因数分解できる（同じ n を使う別の鍵）
- 見分け方: 自分の鍵の組（e1、d1）が与えられ、同じ n で他人（e2）の暗号文を解く問題。秘密鍵が漏れたのに、p と q が書かれていない。
- 解法: `k = e·d − 1` は φ(n) の倍数なので、k を 2^t · r に分け、乱数 g について `g^r, g^(2r), ...` の中に 1 でない平方根を探す。それと n の gcd が p になる。p と q が分かれば、他人の d2 も計算できる。
- コードやペイロードの要点: PyCryptodome の `RSA.construct((n, e, d))` は、内部でこの計算をして p と q を出す。手で書くなら 20 行ほど。もっと簡単に、`d2 = inverse(e2, k)` でも復号できることが多い（k が φ の倍数で、e2 と互いに素なら）。
- 落とし穴: 異なる e で同じ平文を暗号化している型は、既存の「同じ n、異なる e で同じ平文を暗号化（共通の法）」で、d は要らない。
- 出典（URL 未確認）: 2015〜2018 年の入門〜中級 CTF（picoCTF 2017 の RSA の連問、ASIS など）。

### [Crypto] 公開鍵の PEM / DER を読み、RsaCtfTool で既知の攻撃をまとめて試す（既存「RSA の素因数が簡単に分かる」への補足）
- 見分け方: `-----BEGIN PUBLIC KEY-----` のファイルと、base64 か生のバイナリの暗号文が配られる。n と e の値が書かれていない。問題文に「自分で素数を選んだ」とある。
- 解法: `openssl rsa -pubin -in key.pem -text -noout` で n と e を出す。まず `RsaCtfTool.py --publickey key.pem --uncipherfile flag.enc` で、小さい素因数、Fermat、Wiener、factordb などをまとめて試す。秘密鍵を作れたら `openssl rsautl -decrypt`（または `pkeyutl`）で復号する。
- コードやペイロードの要点: PyCryptodome の `RSA.import_key(open('key.pem').read())` で n と e を取る。復号した結果の先頭が `00 02` なら PKCS#1 v1.5 のパディングなので、`00` の後ろを取る。
- 落とし穴: n が素数のべきや、3 つ以上の素数の積のこともあり、`openssl` で秘密鍵の PEM を作れないことがある。そのときは Python で d を計算して直接復号する。暗号文が base64 なら、先に戻す。
- 出典: AlexCTF 2017「CR4: Poor RSA」 https://github.com/ctfs/write-ups-2017/tree/master/alexctf-2017/cryptography/cr4-poor-rsa-200

### [Crypto] Paillier 暗号（加法準同型）の性質を使う
- 見分け方: 暗号文が n² を法として計算されている。`g = n + 1` や、`c = g^m · r^n mod n²` の式がある。暗号文を掛けると平文が足し算される。
- 解法: 準同型を使って、`c1 · c2 mod n² = E(m1 + m2)` や `c^k = E(k·m)` で、求められた平文の暗号文を作る。n が小さいか、サーバの出力から復元できるなら、素因数分解して `λ = lcm(p−1, q−1)`、`L(x) = (x−1)/n` で復号する。
- コードやペイロードの要点: 復号は `m = L(pow(c, λ, n²)) · inverse(L(pow(g, λ, n²)), n) mod n`。値が n² 未満であることから、n の下限は最大の出力の平方根になる。
- 落とし穴: RSA と取り違えると、n² を法にしていることを見落とす。復号オラクルが特定の平文を拒むなら、`c · E(1)` で 1 を足した暗号文を送り、結果から 1 を引く。
- 出典: SECCON 2015 予選の Paillier の問題（p4 のディレクトリ名は paillier_crypto_200。出力の関係から n を戻して復号する） https://github.com/p4-team/ctf/tree/master/2015-12-05-seccon/paillier_crypto_200

### [Crypto] CBC の IV に鍵を使っている（IV = key）
- 見分け方: 配られたソースで `AES.new(key, AES.MODE_CBC, key)` か `iv = key`。IV が出力にも表示されない。復号の結果、またはエラーの文に、復号した平文が表示される。
- 解法: 3 ブロックの暗号文 `C1 || 0^16 || C1` を復号させる。得られた平文 P1、P2、P3 について `key = P1 XOR P3` になる。
- コードやペイロードの要点: `C1` は、自分で暗号化させた任意の暗号文の最初のブロックを使う。返ってきた平文を 16 バイトずつに分け、1 番目と 3 番目を XOR する。
- 落とし穴: パディングの検査で落ちる場合は、最後に正しいパディングになる 4 ブロック目を付ける（または、パディングのエラー文に平文が含まれていないか確かめる）。鍵が分かれば、IV も分かるので、あとは普通に復号する。
- 出典（URL 未確認）: 2015〜2018 年の中級 CTF（Cryptopals の第 27 問の形で、CTF でも繰り返し出た）。

### [Crypto] CBC-MAC の偽造（連結した 2 つのメッセージ、IV を選べる）
- 見分け方: 認証に CBC-MAC を使っている。メッセージの長さが固定されていない。IV を利用者が送れる。2 つの正しいメッセージとタグが得られる。
- 解法: メッセージ M1 のタグ T1 と、M2 のタグ T2 があれば、`M1 || (M2 の 1 ブロック目 XOR T1) || M2 の残り` のタグは T2 になる。IV を送れるなら、1 ブロック目の改ざんを IV の XOR で打ち消せる（`IV' = IV XOR P1 XOR P1'`）。
- コードやペイロードの要点: 1 ブロックだけ書き換えたい（`from=alice` を `from=admin` にする）ときは、IV を操作する。パディングがあるなら、M1 のパディングを含めて連結する。
- 落とし穴: 長さを先頭に付けた CBC-MAC や、CMAC では効かない。IV が固定（0）なら連結の方法だけが使える。CBC の暗号文のビット反転は既存のカードを見る。
- 出典（URL 未確認）: 2016〜2019 年の中級 CTF（Cryptopals の第 49 問と同じ形）。

### [Crypto] DES の弱い鍵、56 ビットの鍵を縮めた総当たり
- 見分け方: DES か 3DES を使っている。鍵がパスワードから作られる（8 文字の ASCII なので、実際の鍵空間が小さい）。暗号化を 2 回すると元に戻る。同じ鍵の 2 回の暗号化をしている。
- 解法: 弱い鍵（`0101010101010101`、`FEFEFEFEFEFEFEFE`、`E0E0E0E0F1F1F1F1`、`1F1F1F1F0E0E0E0E`）では、暗号化と復号が同じ処理になるので、暗号文をもう一度暗号化すれば平文に戻る。パスワード由来なら、各バイトの最下位ビットが無視される（パリティ）ことも使って候補を減らし、既知平文（パディングだけのブロックなど）で総当たりする。
- コードやペイロードの要点: パディングだけの最後のブロック（`\x08 * 8`）は、どの暗号文でも同じ平文になるので、既知平文に使える。hashcat の DES（`-m 14000`）は、平文と暗号文の組から 56 ビットを GPU で探せる。
- 落とし穴: 2 重の DES は、既存の「中間一致」カードで解く。半弱い鍵（semi-weak）の組では、片方の鍵の暗号化が、もう片方の鍵の復号になる。
- 出典: HITCON CTF 2018「Oh My Raddit」（DES-ECB で、パディングのブロックの繰り返しから鍵の候補を絞る） https://github.com/orangetw/My-CTF-Web-Challenges

### [Crypto] ラウンド数の少ない自作 Feistel 構造
- 見分け方: 自作の暗号で、ブロックを左右に分け、`L, R = R, L ^ F(R, k)` を数回繰り返している。ラウンドが 1〜4 回。F が線形（XOR、加算）か、鍵だけに依存している。
- 解法: ラウンドを紙に展開して、出力を入力と鍵の XOR で書く。F が鍵だけの関数なら、各ラウンドは鍵の XOR と同じなので、既知平文 1 組から等価な鍵を出せる。F が非線形でも、ラウンドが 2〜3 回なら、ラウンド鍵を 1 つずつ総当たりできる（鍵が短ければ）。
- コードやペイロードの要点: 2 ラウンドなら `L2 = L0 ^ F(R0,k1)`、`R2 = R0 ^ F(L2... )` のように式を書く。z3 に F を書いて、鍵を変数にして解かせてもよい。
- 落とし穴: 最後のラウンドで左右を入れ替えるかどうかで式が変わる。復号の関数が配られていない場合は、ラウンドの順を逆にすれば作れる（Feistel は F の逆関数が要らない）。
- 出典（URL 未確認）: 2016〜2019 年の中級 CTF（CSAW、HackIM、Harekaze の自作暗号の問題）。

### [Crypto] Shamir の秘密分散、多項式の係数を連立方程式で出す
- 見分け方: 「シェア」「share」「(x, y) の組が k 個」が出る。サーバが多項式の値を返す。flag が多項式の定数項になっている。
- 解法: k 個の点があれば、k−1 次の多項式は一意に決まるので、ラグランジュ補間で `f(0)` を求める。点が足りなくても、係数が小さい、法が小さい、x に 0 か法の倍数を入れられる、といった抜けがあれば解ける。
- コードやペイロードの要点: SageMath の `PolynomialRing(GF(p), 'x').lagrange_polynomial(points)(0)`。法がなく整数の多項式なら、x に十分大きい値を入れると、出力の桁から係数をそのまま読める（`x = 2^1024` を送るなど）。
- 落とし穴: 法 p の有無で計算が違う。整数の範囲なら、有理数で解く。x を自分で選べるなら、x=0 が拒否されていても、x=p（法の倍数）が通ることがある。
- 出典（URL 未確認）: SECCON Beginners CTF 2019「[warmup] Party」（3 次の多項式の値から定数項を連立方程式で出す）、2017〜2019 年の入門 CTF。

### [Crypto] 中国の剰余定理（CRT）で連立合同式を解く
- 見分け方: 「x を 3 で割ると 2 余り、5 で割ると 3 余り……」のように、法と余りの組が並ぶ。複数の小さい法で計算した結果だけが返る。
- 解法: 法が互いに素なら、CRT で積の法の解が 1 つ決まる。flag が積の法より小さければ、その解が flag そのもの。
- コードやペイロードの要点: sympy の `crt(moduli, residues)`。SageMath の `crt(residues, moduli)`（引数の順が sympy と逆）。
- 落とし穴: 法が互いに素でないなら、`sympy.ntheory.modular.solve_congruence` を使う（矛盾があれば解なし）。法の積が flag より小さいと、解が 1 つに決まらないので、flag の書式から候補を絞る。RSA の同報攻撃は既存のカードを見る。
- 出典（URL 未確認）: 2015〜2019 年の入門 CTF（数学パズルの枠）。

### [Crypto] CRC32 は線形なので、短い中身を総当たりで戻せる、値を合わせて書き換えられる
- 見分け方: 暗号化された zip の中に、とても小さい（1〜6 バイト）ファイルがあり、CRC32 だけが見える。改ざんを CRC32 で検出していて、データも CRC も変えられる。
- 解法: 中身が 6 バイト以下なら、CRC32 が一致する文字列を総当たりで探す（印字可能な ASCII なら数分）。CRC で改ざんを防いでいる場合は、末尾に 4 バイトを足すか書き換えて、好きな CRC にそろえる（CRC は線形なので、4 バイトで任意の値に合わせられる）。
- コードやペイロードの要点: `zipinfo -v` か Python の `zipfile` で、各ファイルの CRC とサイズを読む。総当たりは `binascii.crc32` を使う（C で書くと速い）。CRC を合わせるには `crc32forge` などの道具を使う。
- 落とし穴: 大きいファイルの CRC は多くの文字列と一致するので、6 バイトほどを超えると候補が絞れない。zip のパスワードを解く方法と bkcrack は、既存の Forensics のカードを見る。
- 出典（URL 未確認）: 2016〜2019 年の中国系 CTF と、国内の入門 CTF の zip 問題（「CRC32 碰撞」の名で頻出）。

### [Crypto] OpenSSL の enc で暗号化したファイル（Salted__ の頭）をパスワードの辞書で開ける
- 見分け方: ファイルの先頭 8 バイトが `Salted__`、続く 8 バイトが salt。問題文にパスワードの手がかり（短い、辞書にある）がある。
- 解法: 暗号の種類（aes-256-cbc が多い）と、鍵の導き方（OpenSSL 1.1.0 以降の既定は `-md sha256`、それより前は md5、`-pbkdf2` の有無）を試しながら、辞書のパスワードで復号する。復号の結果が読める文字か、既知のファイルのマジックナンバーかで判定する。
- コードやペイロードの要点: `bruteforce-salted-openssl -t 4 -f rockyou.txt -c aes-256-cbc -d sha256 file.enc`。手で書くなら `openssl enc -d -aes-256-cbc -md md5 -in f -k "$pw" 2>/dev/null` を回す。
- 落とし穴: パディングの検査だけで判定すると、256 回に 1 回ほど誤って通るので、中身も確かめる。`-md` を間違えると、正しいパスワードでも失敗する。
- 出典（URL 未確認）: 2015〜2018 年の入門 CTF（picoCTF、TAMUctf、Pragyan の「暗号化されたファイル」の問題）。

### [Crypto] e=3 の RSA 署名を、パディングの検査が甘いことを使って偽造する（Bleichenbacher 2006）
- 見分け方: RSA の署名の検証で、e=3。PKCS#1 v1.5 の `00 01 FF ... FF 00 <ASN.1> <ハッシュ>` を、左から読んでハッシュを取り出すだけで、後ろに続くバイトを見ていない（または FF の数を確かめていない）。
- 解法: 正しい形の前半（`00 01 FF 00 ASN.1 ハッシュ`）の後ろに、好きなゴミを付けた値を作り、その整数の 3 乗根を切り上げた値を署名にする。3 乗した結果の上位が正しい形になれば、検証を通る。
- コードやペイロードの要点: `target = int.from_bytes(prefix + b'\xff'*k, 'big')`、`s = iroot(target, 3) + 1` のようにして、`pow(s, 3)` の上位バイトを確かめる。n が 2048 ビット以上あれば余裕がある。
- 落とし穴: FF の数を確かめている実装では、ゴミを置ける場所がなくなる。ハッシュの種類（SHA-1 か SHA-256）ごとに ASN.1 の頭が違うので、正しいものを付ける。
- 出典（URL 未確認）: 2015〜2019 年の中級 CTF（Cryptopals の第 42 問と同じ形）。

---

## 補足: 今回は書かなかった型

依頼の例にあった次の型は、既存のカードで扱われているので書いていない。magic hash の `0e` と strcmp に配列（398）、php://filter（440）、XXE（414）、SQLi の WAF 回避（405）、Shellshock（359）、padding oracle（46）、Flask の session の偽造（387）、Node の eval（386）、古典暗号の自動判定（53）、単換字の頻度分析（40、47）、RSA の e=1 と n が素数と共通因数の GCD と Coppersmith の易しい型（27、29、33、34）、Base 系の多段（56、164、306）、crib dragging（63）、ハッシュの総当たり（45）。
