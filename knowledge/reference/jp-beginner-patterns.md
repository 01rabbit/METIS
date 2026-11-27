# 国内の初級〜中級 CTF の解法の型（未収集の大会から）

対象: CpawCTF、ksnctf、TSG CTF / TSG LIVE! CTF、Harekaze CTF / mini、InterKosenCTF、TokyoWesterns CTF の warmup、SECCON Beginners CTF 2019〜2022、WaniCTF 2020〜2023、SECCON 2018（日本語の題材）。
既存カードの題名一覧と重なる型は外し、重なるが要点が違うものは「補足」と書いた。

出典の扱い: 「writeup 未確認」と書いたカードは、日本の作問の癖として一般知識から書いたもの。具体的な writeup の URL は検索で見つからなかった。本番で当てはめる前に検算すること。

---

## A. 日本語・日本文化に特有の型

### [Misc] 和文モールス（欧文の表で読むと意味が通らない）
- 見分け方: モールス符号を欧文の表で読むと、子音ばかりの文字列や意味のない文字列になる。問題文が日本語で、「無線」「戦時中」「電報」「アマチュア無線」などの話が出る。`-..---`（和文の始まりを示す「ホレ」）や `...-.`（「ラタ」、終わり）が含まれる。
- 解法: 和文符号の表（イロハ順。例: `.-` が「イ」、`.-.-` が「ロ」）で仮名に戻す。濁点（`..`）と半濁点（`..--.`）は前の文字に付ける。仮名をローマ字や英単語に直すと flag になることが多い。
- 道具: CyberChef の From Morse Code は欧文だけ。和文は自前の表を Python の dict で作る。オンラインの和文モールス変換器も使える。
- 落とし穴: 1 つの符号列が、欧文と和文の両方で読める。欧文で読めても意味が通らなければ和文を試す。長音「ー」は `.--.-`。
- 出典: writeup 未確認（一般知識）。欧文モールスの読み取りは CpawCTF Level 2 Q13 にある: https://zenn.dev/mattsunkun/articles/646ea8cc727dae

### [Misc] ポケベル打ち（2 桁の数字で仮名 1 文字）と携帯電話のトグル入力
- 見分け方: 1〜0 の数字だけの列で、桁数が偶数。11〜15、21〜25 のように 1 桁目と 2 桁目がどちらも 0〜5 付近に集まる（ポケベル打ち）。または `2 22 222 7777` のように同じ数字が繰り返される（トグル入力、英字なら multi-tap）。題名や問題文に「ポケベル」「ベル友」「90 年代」「ガラケー」「0840（おはよう）」などが出る。
- 解法: ポケベル打ちは 1 桁目が行（1=あ行、2=か行 … 0=わ行）、2 桁目が段（1=あ段 … 5=お段）。例: 11=あ、25=こ。英字と数字は 6 列目以降に割り当てる。トグル入力は、キーの番号で行を決め、押した回数で段を決める。
- 道具: Python の 10×10 の表。オンラインのポケベル変換器。
- 落とし穴: 6〜0 の列の割り当て（英字、数字、記号）は機種によって違う。濁点は 04 など、機種ごとに違う番号で付く。語呂合わせ（4649=よろしく、0840=おはよう）が混ざっていることもある。
- 出典: writeup 未確認（一般知識）。2 タッチ入力の規則の説明（ゲームの紹介ページ）: https://apps.apple.com/us/app/%E3%83%9D%E3%82%B1%E3%83%99%E3%83%AB%E3%82%BF%E3%82%A4%E3%83%A0%E3%82%A2%E3%82%BF%E3%83%83%E3%82%AF/id1516298801

### [Crypto] 仮名の換字（五十音順やいろは順のシフト、五十音表の座標）
- 見分け方: 暗号文がひらがなかカタカナで、日本語として読めない。または 2 桁の数字が並び、どちらの桁も 1〜5 や 1〜10 に収まる（行と段の座標）。「いろは」「47」「五十音」「あかさたな」などの手がかりがある。
- 解法: (1) 五十音順（46 字、または「ゐ」「ゑ」を含む 48 字）で k 文字ずらすシーザーを、全部の k で試す。(2) いろは順（47 字）で同じことをする。(3) Unicode の符号位置で単純にずらしている場合もある（ぁ〜ん は U+3041〜U+3093 で、小書き文字と濁音が間に入る）。(4) 座標の場合は、五十音表の（行、段）として読む。
- 道具: Python で 3 種類の並び順の表を作り、全シフトを出力して目で読む。
- 落とし穴: 濁音と半濁音を、清音と別の文字として数えるかどうかで並びが変わる。小書きの「っ」「ゃ」の扱いもそう。並び順は 3 種類とも試す。
- 出典: writeup 未確認（一般知識）。英字のシーザーの例（ksnctf Easy Cipher）: https://zenn.dev/nabeen/articles/2020-09-28-ksnctf-writeup-easy-cipher

### [Misc] かな入力・JIS 配列のキーの位置で、英字と仮名を行き来する（既存「USB キーボード（HID）のキャプチャから打鍵を復元」への補足）
- 見分け方: USB キーボードのキャプチャを US 配列の表で戻すと、記号の部分だけがおかしくなる（`{` `}` `_` が出ない）。または、意味のない英字列が「かな入力のまま打ったもの」に見える（例: `3ue` は、かな入力で打つと「あなた」）。
- 解法: HID の使用コードを JIS 配列の表で読み替える。0x87 は「ろ」のキーで、Shift を押すと `_`。0x89 は円記号（`¥`、`|`）。`[` と `]` の位置も US とずれる。かな入力の場合は、JIS かな配列の表（例: Q=た、A=ち、3=あ）でキーを仮名に戻す。
- 道具: 自前の対応表（US 配列と JIS 配列の 2 つを用意しておく）。tshark で usb.capdata（usbhid.data）を取り出す。
- 落とし穴: 修飾キーのバイト（Shift は 0x02 か 0x20）を見ないと、大文字と記号が抜ける。0x88（カタカナ/ひらがな）、0x8A（変換）、0x8B（無変換）、0x35（半角/全角）が出てきたら、入力モードが切り替わっている。
- 出典: FIT-HACK CTF 2017（JIS 配列の表で補正した writeup）: https://ctftime.org/writeup/6390 ／ setodaNote CTF 2021 Logger（MikanOS の変換表を流用）: https://mikecat.github.io/ctf-writeups/2021/20210821_setodaNote_CTF/Network/Logger

### [Forensics] 文字化けを元に戻す（UTF-8 を CP932 で読んだ、Shift_JIS を Latin-1 で読んだ）
- 見分け方: 「縺ゅ≠」「繧」「譁」のような漢字が多い（UTF-8 の日本語を CP932 として読んだときの形）。「ã‚」「Ã」が多い（UTF-8 を Latin-1 として読んだ形）。「�」が混ざる。`file` の結果が ISO-8859 text なのに日本語らしい。
- 解法: 化けた文字列を、誤って読んだ文字コードでバイト列に戻し、正しい文字コードで読み直す。Python なら `s.encode('cp932').decode('utf-8')` や `s.encode('latin-1').decode('cp932')`。何重にも化けている場合は 1 段ずつ戻す。文字コードが分からないときは `nkf -g` か chardet で推定し、UTF-16LE と UTF-16BE も試す。
- 道具: nkf、iconv、Python、CyberChef（Decode text / Encode text）。
- 落とし穴: 化けたときに表せない文字が「?」に置き換わっていると、元に戻せない。errors='replace' を使わず、まず errors='strict' で 1 つずつ試す。Windows の「メモ帳」で作ったファイルには BOM（EF BB BF、FF FE）が付いていることがある。
- 出典: ImaginaryCTF 2022/08（nkf で UTF-16 として読み直して出た例）: https://zenn.dev/nameki/articles/129c570d0d7b28 ／ WaniCTF 2023 Just_mp4（MP4 の中の UTF-16 の文字列）: https://qiita.com/kusano_k/items/b63cc22c38cbf172f79d

### [Forensics] zip の中のファイル名が Shift_JIS で化けている
- 見分け方: Windows で作られた zip を Linux か macOS で開くと、ファイル名が `ƒtƒ@ƒCƒ‹` や `?????` になる。zip のヘッダの汎用ビットフラグの bit 11（UTF-8 のフラグ）が 0。
- 解法: `unzip -O cp932 x.zip`（古い unzip なら `-O sjis`）で展開する。Python の zipfile は、bit 11 が 0 の名前を cp437 として読むので、`name.encode('cp437').decode('cp932')` で戻す。日本語のファイル名そのものが、flag の一部や次の zip のパスワードになっていることがある。
- 道具: unzip（Info-ZIP、`-O` オプションに対応した版）、Python の zipfile、7z（`-mcp=932`）。
- 落とし穴: macOS で作った zip のファイル名は UTF-8 で、しかも濁点が NFD（「か」と「゛」の 2 文字）に分かれている。`unicodedata.normalize('NFC', name)` でまとめてから比べる。
- 出典: writeup 未確認。unzip -O cp932 の使い方（技術記事）: https://qiita.com/you_matz/items/74ad5fbec3c50a834623 ／ macOS で作った zip の場合: https://dev.classmethod.jp/articles/mac-zip-character-corruption-ocp932/

### [Forensics/Network] メールの件名の MIME encoded-word と ISO-2022-JP（JIS コード）
- 見分け方: .eml や SMTP、IMAP の pcap に `=?ISO-2022-JP?B?GyRC...?=` や `=?UTF-8?B?...?=` や `=?Shift_JIS?Q?...?=` がある。本文に ESC のバイト（`1B 24 42`、`1B 28 42`）が入っている。
- 解法: B は Base64、Q は quoted-printable。Python の `email.header.decode_header` でまとめて戻すか、Base64 を戻してから `decode('iso-2022-jp')` する。添付ファイルは `email` モジュールで multipart を順にたどって取り出す。
- 道具: Python の email、nkf（`nkf -mQ` などで MIME をデコードする）、Thunderbird で .eml を開く。
- 落とし穴: ISO-2022-JP はエスケープシーケンスで文字集合を切り替えるので、行の途中だけを切り出すと化ける。半角カナ（JIS X 0201 のカナ）は ISO-2022-JP の規格外だが、混ざっていることがある。その場合は `iso2022_jp_ext` や `cp50220` を試す。
- 出典: JNSA の CTF（件名が UTF-8 の B エンコードのフィッシングメール）: https://qiita.com/Saku0512/items/8d870be2061b2f56fa0a

### [Web] Shift_JIS の「5C 問題」（2 バイト目が `\` の文字）でエスケープを食わせる（既存「addslashes() と GBK の組み合わせ（ワイドバイトの SQLi）」への補足）
- 見分け方: PHP や Perl のアプリが Shift_JIS（CP932）で動いている（`mb_internal_encoding`、`Content-Type: text/html; charset=Shift_JIS`、`SET NAMES sjis`）。入力を `addslashes` や自前の `\` エスケープで処理している。
- 解法: Shift_JIS の 2 バイト文字には、2 バイト目が 0x5C（`\`）の文字がある（「ソ」= 83 5C、「表」= 95 5C、「能」= 94 5C）。逆に、1 バイト目になれるバイト（0x81〜0x9F、0xE0〜0xFC）を `'` の前に置くと、エスケープで足された `\` がそのバイトと合わさって 1 文字になり、`'` が生のまま残る。`%82%27` などを送る。逆向きの使い方として、「ソ」の 2 バイト目の `\` を使い、閉じ引用符をエスケープさせることもできる。
- 道具: curl（`--data-urlencode` を使わず、生の %XX を送る）、Burp。
- 落とし穴: DB の接続の文字コードがアプリと同じ（両方 sjis）だと、この方法は効かない。アプリ側と DB 側で文字コードが食い違っているときに効く。EUC-JP には、2 バイト目が 0x5C になる文字はない。
- 出典: writeup 未確認（一般知識。GBK 版の型は既存カードにある）。

### [Web/Misc] Python の int()・isdigit()・re の `\d` は全角数字や他の言語の数字を受け付ける
- 見分け方: Python のサーバーが「数字だけ」「ASCII の 0〜9 以外は拒否」のつもりで `isdigit()`、`isdecimal()`、`re.match(r'\d+')` を使っている。その後で `int()` や `float()` に渡している。または、文字列としての比較（禁止語や長さ）と数値としての比較の両方をしている。
- 解法: `int('１２３')` は 123 になる（全角数字、アラビア・インド数字 `٣`、デーヴァナーガリー数字なども同じ）。`re` の `\d` は、str のパターンでは Unicode の数字にも一致する（`re.ASCII` が付いていない限り）。文字列の検査では「123 ではない」のに、数値では 123 になる値を送る。`'²'.isdigit()` は True なのに `int('²')` は例外になる、という差を使って、例外の経路に入れることもできる。
- 道具: `python3 -c "print(int('１２３'))"` で確かめる。curl で UTF-8 のまま送る。
- 落とし穴: JavaScript の `Number('１２３')` は NaN、`parseInt('１２３')` も NaN で、Python と違う。PHP の `is_numeric('１２３')` は false。サーバーの言語ごとに確かめる。
- 出典: EasyCTF（isdigit を通る Unicode の数字を使う）: https://ctftime.org/writeup/8811 ／ 同じ型の別の問題: https://ctftime.org/writeup/8837

### [Web] DB の照合順序で、全角と半角、大文字と小文字、濁点の有無が同じ文字になる（既存「DB の型変換・長さ切り捨てを使う論理バグ（MySQL）」への補足）
- 見分け方: MySQL か MariaDB で、ユーザー名の重複チェックやログインに `WHERE name = ?` を使っている。アプリ側では、文字列が admin と完全に一致するかを見て禁止しているだけ。
- 解法: `utf8mb4_unicode_ci` や `utf8mb4_general_ci` の照合順序では、`ａｄｍｉｎ`（全角）、`ADMIN`、`ädmin` が admin と等しくなる。`utf8mb4_unicode_ci` では「は」と「ば」と「ぱ」、ひらがなとカタカナまで同じと見なすことがある（照合順序の版による）。アプリ側の禁止語チェックをすり抜けた名前で登録し、admin の行と取り違えさせる。
- 道具: 手元の MySQL の Docker で `SELECT 'ａｄｍｉｎ' = 'admin' COLLATE utf8mb4_unicode_ci;` を試す（metis sandbox の中で）。
- 落とし穴: `utf8mb4_bin` や `utf8mb4_0900_as_cs` では等しくならない。DDL か `SHOW FULL COLUMNS` で照合順序を確かめる。末尾の空白を無視する（PAD SPACE）のも同じ仲間の挙動。
- 出典: LA CTF 2025（MariaDB の utf8mb4_unicode_ci がアクセントと大小を無視する）: https://ctftime.org/writeup/40022 ／ 照合順序による同一視の資料（Synacktiv、フランス語）: https://www.synacktiv.com/sites/default/files/2025-11/noraj_unicode_comportements_implicites_bdd.pdf

### [Misc] 漢字やハングルだらけの意味のない文字列（base65536、base32768、base2048、UTF-16 の誤読）
- 見分け方: CJK の漢字やハングル、珍しい Unicode の文字が隙間なく並び、中国語としても日本語としても読めない。文字の数が、元になるバイト数の半分くらい。
- 解法: base65536（1 文字で 16 ビット）、base32768（Twitter の文字数対策の 15 ビット）、base2048（11 ビット）を順に試す。UTF-8 のバイト列を UTF-16 として読んだだけのこともあり、その場合は `s.encode('utf-16-le')` でバイト列に戻す。戻した結果が、さらに Base64 などになっていることがある。
- 道具: Python の base65536 と base32768 のパッケージ（インストールは CI 経由。手元では dCode で確かめる）、CyberChef の Magic。
- 落とし穴: 漢字だから日本語だろうと決めつけて、翻訳や文字コードの変換に時間を使う。まず文字の符号位置の分布を見る（U+3400〜U+9FFF が均一に出るなら、エンコードされたデータ）。
- 出典: BSidesNYC（Base65536 を見分けてデコードした）: https://blog.osiris.cyber.nyu.edu/bsidesnyc-ctfd-writeup-baseic-encoding ／ Google CTF 2021 Beginners shenzhen office（Python の base65536）: https://0xf4b1.github.io/ctftime/gctf-2021-beginners/6-shenzhen-office

### [Crypto] 日本語の BIP39 ニーモニック（ひらがなの単語の列）
- 見分け方: 12、15、18、21、24 語のひらがなの単語の列（「あいこくしん あいさつ …」）。16 進の entropy や seed と組になっている。仮想通貨、ウォレット、「ニーモニック」などの言葉が出る。
- 解法: 日本語の単語表（2048 語）で、各単語を 11 ビットの番号に直し、並べてから末尾のチェックサムのビットを外すと entropy になる。seed は PBKDF2-HMAC-SHA512（2048 回、塩は "mnemonic" とパスフレーズ）で求める。欠けた 1 語は、2048 通りを総当たりして、チェックサムか既知の seed の接頭辞と合うものを選ぶ。
- 道具: Python の mnemonic パッケージ（`Mnemonic('japanese')`）、BIP39 の公式の単語表。
- 落とし穴: 日本語の単語は、区切りが全角空白（U+3000）。seed を計算する前に NFKD で正規化する。半角空白で区切ると、別の seed になる。
- 出典: SECCON 2018 Online CTF mnemonic: https://ctftime.org/writeup/12053

### [Rev/Misc] 顔文字や記号だけで書かれたコード（aaencode、jjencode、ppencode）
- 見分け方: JavaScript が `ﾟωﾟﾉ= /｀ｍ´）ﾉ ~┻━┻` のような顔文字だけでできている（aaencode）。`$=~[];$={___:++$` のような記号だけ（jjencode）。Perl が予約語（`print`、`length`、`ord` など）を並べただけに見える（ppencode）。どれも日本の作者が作った難読化。
- 解法: JavaScript なら、末尾の実行の部分（`('_')` や `()`）を外し、`Function` を `console.log` に差し替えるか、`toString()` を呼んで中身のソースを出す。Node で実行するときは metis sandbox の中で行う。ppencode の場合は、予約語の長さや並びが文字を表すので、eval の直前で出力させる。Harekaze 2019 の Twenty-five は、ppencode に単一換字を重ねていて、Perl の予約語の一覧を使った頻度分析で解かれた。
- 道具: Node（sandbox の中で）、ブラウザの開発者ツール、de4js、オンラインの aaencode と jjencode のデコーダ。
- 落とし穴: 中身をそのまま実行すると、外部への送信や無限ループが仕込まれていることがある。実行ではなく、出力だけをさせる。
- 出典: Harekaze CTF 2019 Twenty-five（ppencode と換字）: https://qiita.com/kusano_k/items/1e90d8a0840c7e23ef75 ／ aaencode の例（他大会）: https://hackmd.io/@aziz/rev3kwriteup

### [OSINT/全般] 答えのローマ字表記の揺れ（ヘボン式と訓令式、長音、撥音）
- 見分け方: flag が日本の地名、人名、川や駅の名前など。flag の形式が `cpaw{英字}` のように、ローマ字での入力を求めている。
- 解法: ヘボン式（shi、chi、tsu、fu、ji）を最初に試す。誤答なら訓令式（si、ti、tu、hu、zi）を試す。長音は書かない（Tokyo）、ou、oh、ō の順に試す。撥音の n は、b、m、p の前で m にするか（Shimbashi か Shinbashi か）も揺れる。「川」を kawa にするか gawa にするか、river にするかも問題文で確かめる。
- 道具: 地図で確かめた正式名称と、自治体のローマ字表記（駅名標、道路標識）。
- 落とし穴: 候補を総当たりで提出しすぎると、誤答の回数の制限やペナルティにかかる。まず問題文の例や他の問題の flag の書き方に揃える。
- 出典: CpawCTF Q10 River（EXIF の GPS から川を特定し、ヘボン式に注意すると書かれている）: https://qiita.com/shuki/items/5c71ba2d1e62e79b486d

### [Misc] 問題文の言葉遊び（縦読み、題名のダジャレ、ローマ字の手がかり、数字の語呂合わせ）
- 見分け方: 日本語の問題文の行頭の文字をつなぐと単語になる（縦読み、折句）。題名が日本語のダジャレになっている（「ワニ」「なに」）。数字の列が語呂合わせ（39=サンキュー、831=やさしい、4649=よろしく）。
- 解法: 問題文をそのまま貼って、行頭、行末、各行の n 文字目を縦に読む。題名をローマ字にしてみる。ローマ字の単語をそのまま次のパスワードにしてみる（WaniCTF 2021 spring の secure document では、手がかりの「nani」がパスワードの一部だった）。
- 道具: Python で行ごとに 1 文字目を取り出す。ひらがなのローマ字変換（pykakasi）。
- 落とし穴: 問題文の改行は、ブラウザの表示幅で変わることがある。HTML のソースか、API が返す生の文字列で行を数える。
- 出典: WaniCTF 2021 spring secure document（AutoHotkey のホットストリングと「nani」の手がかり）: https://qiita.com/kusano_k/items/40891d97a7a299e4f858 ／ 縦読みについては writeup 未確認（一般知識）。

### [Misc] 和暦・干支・旧暦の月名・漢数字（大字）で書かれた数値や日付
- 見分け方: 「令和三年」「平成31年」「皇紀」「睦月、如月」「甲子、丙午」「壱弐参拾」「〇」などが問題文やファイルにある。日時から UNIX 時刻や seed を出す問題の手がかりになっている。
- 解法: 和暦は、明治=1867、大正=1911、昭和=1925、平成=1988、令和=2018 を足すと西暦になる（元年は 1 年として数える）。干支は 60 年周期で、甲子は西暦を 60 で割った余りが 4 の年。月の和名は 1 月の睦月から 12 月の師走。大字は 壱=1、弐=2、参=3、拾=10、萬=10000。日本時間（JST、UTC+9）で時刻を変換する。
- 道具: Python の datetime（タイムゾーンは `ZoneInfo('Asia/Tokyo')`）、自前の対応表。
- 落とし穴: 平成 31 年と令和元年は、同じ 2019 年で、5 月 1 日が境目。昭和 64 年は 1 月 7 日までしかない。時刻の seed を探すときは、JST と UTC の 9 時間のずれを両方試す（既存「時刻由来の鍵の補足」と組み合わせる）。
- 出典: writeup 未確認（一般知識）。

### [Misc] 日本の点字（カナ点字、数符、外字符）（既存「点字・セマフォア・手旗・モールスなど」への補足）
- 見分け方: 点字を英語の点字（Grade 1、Grade 2）で読むと意味が通らない。問題文が日本語。数符（⠼）や外字符（⠰）が頻繁に出る。
- 解法: 日本の点字は 6 点で、母音（1、2、4 の点）と子音（3、5、6 の点）の組み合わせでカナを表す。濁音は濁点符（⠐）を前に付け、拗音は拗音符を前に付ける。数符の後は数字、外字符の後は英字として読む。
- 道具: 日本点字の対応表（日本点字委員会の資料など）、Unicode の点字（U+2800〜）から点の番号に直す Python。
- 落とし穴: 点字は表音で書くので、「は」と「わ」（助詞）、「う」と長音が仮名の表記と違う。読んだ仮名をそのまま flag にしない。
- 出典: writeup 未確認（一般知識）。

### [Crypto] 日本で作られた暗号方式の名前が出る（岡本–内山暗号、Camellia、MISTY1、KCipher-2）（既存「Paillier 暗号（加法準同型）の性質を使う」への補足）
- 見分け方: 問題文やソースに Okamoto–Uchiyama、OU、Camellia、MISTY、KASUMI、KCipher-2 がある。n = p²q の形の公開鍵（岡本–内山暗号）。
- 解法: 岡本–内山暗号は加法準同型なので、Paillier と同じく暗号文どうしを掛けると平文が足し算になる。復号オラクルがあれば、flag の暗号文に Enc(1) を掛けて送るなどで、検査をすり抜けられる。n = p²q なので、p² と q の関係（gcd や、p が既知の値の約数か）も確かめる。Camellia や MISTY1 は、AES と同じく、鍵や nonce の使い方を誤った場合だけを疑う。
- 道具: PyCryptodome（Camellia はない。cryptography パッケージにある）、SageMath。
- 落とし穴: ブロック暗号そのものを解析しようとしない。初級〜中級の問題で弱いのは、モードの使い方や鍵の作り方のほう。
- 出典: WaniCTF 2021 spring OUCS（岡本–内山暗号の準同型を使う）: https://qiita.com/kusano_k/items/40891d97a7a299e4f858

### [Rev] HSP（Hot Soup Processor）で作られた Windows の exe
- 見分け方: Windows の exe の中に `DPMX` の印や `start.ax` という名前があり、`hsp3.exe` 由来のランタイムが入っている。ゲームの問題で、起動すると HSP らしいウィンドウ（「HSP」の表示）が出る。HSP は日本で作られた言語で、国内の大会に出る。
- 解法: exe の中の DPMX のアーカイブから start.ax（中間コード）を取り出し、HSP の逆コンパイラにかける。取り出したスクリプトで flag の描画の部分（文字や色の値）を探す。InterKosenCTF 2020 の Tip Toe では、逆コンパイルした結果の色の値に flag が埋め込まれていた。
- 道具: HSP の逆コンパイラ（hspdeco など）、DPMX の展開ツール、Windows の VM か Wine（sandbox の中で）。
- 落とし穴: DPMX は暗号化されていることがある（HSP 3 の暗号化オプション）。逆コンパイラが版に対応しているかを先に確かめる。実行して遊んで解こうとすると時間がかかる。
- 出典: InterKosenCTF 2020 Tip Toe: https://qiita.com/kusano_k/items/f0774d1fd0aa0ee8f72f

### [Forensics] 日本語のパスワードはローマ字（辞書に日本語の単語を足す）
- 見分け方: 暗号化 zip、Office ファイル、ハッシュの解読で、rockyou.txt では見つからない。問題文やファイル名、作者の名前が日本語。
- 解法: 日本語のよく使う単語をローマ字にした辞書（himitsu、password の代わりの pasuwado、namae、tanjoubi、sakura、日本の地名）を足す。JIS 配列の打ち方（かな入力のまま英字キーを打ったもの）も候補になる。ヒントのある問題では、問題文の言葉をローマ字にしたものと、その大文字や小文字の変形、数字の付け足しを、hashcat のルールで作る。
- 道具: hashcat（ルール best64）、john、日本語の単語表をローマ字にする pykakasi。
- 落とし穴: 「ou」「o」「oh」の長音の揺れ、「shi」と「si」の揺れで別の文字列になる。候補を作るときは両方の表記を入れる。
- 出典: WaniCTF 2021 spring secure document（ローマ字のヒントがパスワードの一部）: https://qiita.com/kusano_k/items/40891d97a7a299e4f858

---

## B. 未収集の大会に出た型（既存カードにない、または補足）

### [Web] 正規表現の検査を時間切れにさせる（ReDoS）
- 見分け方: サーバーが入力を正規表現で検査し、処理に一定以上の時間がかかると別の分岐（flag を返す、エラーを返す）に入る。正規表現に `(…+)+`、`(\w+.?)+` のような入れ子の繰り返しがある。
- 解法: 入れ子の量指定子が、同じ文字を何通りにも分けられることを使う。最後で必ず失敗する文字列（例: 正しい形の部分を長くして、末尾だけ形を崩す）を送り、バックトラックの回数を指数的に増やす。SECCON Beginners 2021 の Mail_Address_Validator では、長い英字の列と偽のドメインで 5 秒の制限を超えさせた。
- 道具: Python の re か Ruby の正規表現で、手元で長さを変えて時間を測る。regex101 の debugger で手順の数を見る。
- 落とし穴: Ruby 3.2 以降や RE2、Go の regexp ではバックトラックの爆発が起きない（メモ化や線形時間のエンジン）。サーバーの言語と版を先に確かめる。既存「preg_match の回数制限（backtrack limit）を超えさせて false を返させる」は PHP の別の型。
- 出典: SECCON Beginners CTF 2021 Mail_Address_Validator: https://zenn.dev/azennto/articles/03b28c692e3c74 ／ 同じ問題の別の writeup: https://qiita.com/tm741_/items/bace80869d5cee8c393f

### [Web] HTTP の Range リクエストで、巨大なファイルや大きさに制限のある応答の一部だけを取る
- 見分け方: 配信が極端に遅い（64 bps など）のに、ファイルが巨大で、flag が末尾にある。または、応答の大きさに上限があり、それを超えると返されない。サーバーが `Accept-Ranges: bytes` を返す。
- 解法: `curl -H 'Range: bytes=-100' URL` で末尾だけを取る。上限がある場合は `bytes=0-10000`、`bytes=10001-20000` と分けて取り、つなげる。
- 道具: curl、Python の requests。
- 落とし穴: nginx の gzip が有効だと Range が効かないことがある。`Accept-Encoding: identity` を付ける。応答のコードが 206 Partial Content であることを確かめる。
- 出典: WaniCTF 2023 64bps: https://qiita.com/kusano_k/items/b63cc22c38cbf172f79d ／ SECCON Beginners CTF 2022 gallery: https://qiita.com/flour/items/91d0c32be2d3446d868f

### [Web] 画像を変換するサービスの ImageMagick に、任意のファイルを読ませる（CVE-2022-44268）
- 見分け方: アップロードした画像を縮小や変換して返すサービス。ImageMagick（`convert`、`magick`）の 7.1.0-49 前後の版を使っている。
- 解法: PNG の tEXt チャンクに `profile` というキーワードで読みたいファイルのパス（`/flag.txt`、`/proc/self/environ`）を入れてアップロードする。変換後の PNG の中に、そのファイルの中身が 16 進で埋め込まれて返るので、`identify -verbose` か Python で取り出して戻す。
- 道具: Python で PNG のチャンクを足すスクリプト（公開の PoC がある）、pngcheck、exiftool。
- 落とし穴: 変換の過程で tEXt チャンクを捨てる設定（`-strip`）だと効かない。返ってくる画像の Raw profile type の部分を探す。
- 出典: WaniCTF 2023 certified1: https://qiita.com/kusano_k/items/b63cc22c38cbf172f79d

### [Web] zip や tar を展開するサービス（Zip Slip の `../`、シンボリックリンクを入れた zip）
- 見分け方: アップロードした zip、tar、docx をサーバーで展開し、中身を表示するか保存する。
- 解法: (1) zip の中のファイル名を `../../app/templates/x.html` のように書き換え、展開先の外に書かせる（Zip Slip）。ファイル名は、16 進エディタで直すか Python の zipfile で付ける。(2) `/flag` へのシンボリックリンクを入れた zip（`zip --symlinks`）を送り、展開後の表示でリンク先の中身を読ませる。Python の tarfile も、古い版では `../` とリンクを検査しない。
- 道具: `ln -s /flag link && zip --symlinks x.zip link`、Python の zipfile、tarfile。
- 落とし穴: ファイル名を書き換えるときは、ローカルファイルヘッダと中央ディレクトリの両方を直す。片方だけだと展開ツールによって結果が変わる。
- 出典: SECCON Beginners CTF 2020 unzip: https://qiita.com/kusano_k/items/501b6e2cc73c194cc4f2 ／ WaniCTF 2023 Extract Service 2: https://qiita.com/kusano_k/items/b63cc22c38cbf172f79d ／ InterKosenCTF 2020 miniblog（tarfile の展開とテンプレートの注入）: https://qiita.com/kusano_k/items/f0774d1fd0aa0ee8f72f

### [Web] 応答に flag の形の文字列があると消される・置き換えられる → 変換してから取り出す
- 見分け方: ファイルは読めているはずなのに、flag の部分だけ空になる、`***` になる、エラーになる。nginx の `subs_filter` や、出力を検査する WAF がある。
- 解法: 読む段階で中身を変換して、flag の形が応答に出ないようにする。PHP なら `php://filter/convert.base64-encode/resource=/flag`。SQL なら `HEX()`、`TO_BASE64()`、`SUBSTR` で 1 文字ずつ。シェルなら `base64`、`rev`、`xxd`。
- 道具: curl、CyberChef。
- 落とし穴: 変換した結果に、偶然 flag の接頭辞の形（例: base64 にした後の文字列）が出ることは、ほぼない。それでも消されるなら、検査が flag の固定の部分ではなく、長さや文字の種類を見ている。
- 出典: TSG LIVE! CTF 2020 WAF: https://st98.github.io/diary/posts/2020-09-21-tsg-live-ctf.html ／ Harekaze CTF 2019 Encode & Encode: https://qiita.com/kusano_k/items/1e90d8a0840c7e23ef75

### [Web] JSON の `\uXXXX` エスケープで、キーワードの WAF をすり抜ける
- 見分け方: リクエストの本文が JSON。WAF が生の本文の文字列に `php`、`flag`、`../` などがあるかを検査している。アプリはその後で `json_decode` してから使う。
- 解法: 禁止語の文字を `php`（php）のようにエスケープする。WAF には禁止語が見えず、デコード後のアプリには元の文字列が渡る。Harekaze 2019 の Encode & Encode では、これに php://filter を組み合わせた。
- 道具: Python の `json.dumps(..., ensure_ascii=True)` で自動的にエスケープできる（英字は自分で `\u` にする）。
- 落とし穴: WAF が JSON をデコードしてから検査している場合は効かない。その場合は、YAML、XML の数値文字参照、URL エンコードの二重化など、デコードの段数の違いを探す。
- 出典: Harekaze CTF 2019 Encode & Encode: https://qiita.com/kusano_k/items/1e90d8a0840c7e23ef75

### [Web] bcrypt は 72 バイトより後ろを無視する
- 見分け方: 署名や認証に `password_hash`（PASSWORD_BCRYPT）や `bcrypt` を使い、「秘密 + ユーザーの入力 + 何か」のように連結した文字列をハッシュにしている。
- 解法: 72 バイトより後ろはハッシュに影響しない。前の部分を長くして、改ざんしたい部分を 72 バイトより後ろに押し出すと、署名を変えずに中身を書き換えられる。パスワードでは、先頭 72 バイトが同じなら、後ろが違っても同じパスワードとして通る。
- 道具: Python の bcrypt で、長さを変えて検証が通るか試す。
- 落とし穴: UTF-8 の多バイト文字は 1 文字で 3〜4 バイトなので、日本語を使うと 72 バイトにすぐ届く。
- 出典: Harekaze CTF 2019 Avatar Uploader 2（72 バイト以降に付け足した session と phar を組み合わせた）: https://qiita.com/kusano_k/items/1e90d8a0840c7e23ef75

### [Web] ファイルの種類の判定方法の違い（finfo のマジックと getimagesize）（既存「ファイルアップロードの検査を回避して webshell を置く」への補足）
- 見分け方: アップロードの検査で、PHP の `finfo_file`（または `mime_content_type`）と `getimagesize` を両方使い、どちらかの結果で分岐している。
- 解法: `finfo` は先頭のマジックバイトしか見ないが、`getimagesize` は IHDR などの構造まで読む。PNG のシグネチャ 8 バイトだけのファイルを送ると、finfo では image/png、getimagesize では失敗になり、想定外の分岐に入る。
- 道具: `printf '\x89PNG\r\n\x1a\n' > a.png`、PHP の手元での確認。
- 落とし穴: どちらの関数の結果を、どの順で検査しているかで、送るファイルが変わる。ソースを読んで分岐表を作る。
- 出典: Harekaze CTF 2019 Avatar Uploader 1: https://qiita.com/kusano_k/items/1e90d8a0840c7e23ef75

### [Web] 署名付きの cookie でも、古い cookie に戻せば状態を巻き戻せる（リプレイ）
- 見分け方: ゲームや残高の状態を、改ざんできない署名付きの cookie（Flask の session、Rails、JWT）に入れている。サーバー側に、使い終わった状態の記録がない。
- 解法: 有利な状態のときの cookie を保存しておき、負けたらその cookie に戻してやり直す。目標の点数に届くまでスクリプトで繰り返す。InterKosenCTF 2020 の matsushima2（ブラックジャック）はこの型。
- 道具: Python の requests.Session（cookie を手で上書きする）。
- 落とし穴: 署名を破ろうとして時間を使う。cookie の中に連番や期限（exp、nonce）がある場合は、巻き戻しの期限を確かめる。
- 出典: InterKosenCTF 2020 matsushima2: https://qiita.com/kusano_k/items/f0774d1fd0aa0ee8f72f

### [Web] HTTP の Digest 認証は、HA1 があればパスワードがなくても通る
- 見分け方: pcap に `WWW-Authenticate: Digest realm=..., nonce=...` と `Authorization: Digest username=..., response=...` がある。パスワードの総当たりが辞書で終わらない。
- 解法: response は MD5(HA1:nonce:nc:cnonce:qop:HA2) で、HA1 = MD5(user:realm:password)。HA1 さえ分かればパスワードは要らない。HA1 は、サイトの別の場所（ksnctf #9 では htdigest のファイルの置き場所）から漏れていることがある。新しい nonce を受け取り、自分で response を計算して送る。
- 道具: Python の hashlib、curl（`--digest` はパスワードが必要なので、ヘッダを手で組む）、Burp。
- 落とし穴: qop が `auth` か `auth-int` かで HA2 の作り方が違う。nc は 8 桁の 16 進。
- 出典: ksnctf #9 Digest is secure!: https://qiita.com/NF0000/items/2f25c14219f2fa931a38 ／ 同じ問題の別の writeup: https://qiita.com/Chanchii/items/adfa57b81b82afdb9b3f

### [Web] ログインの応答時間でユーザーの存在が分かる（タイミングによるユーザー列挙）
- 見分け方: ユーザーが存在するときだけパスワードのハッシュ計算（bcrypt など、遅い処理）をする実装。応答の本文は同じなのに、時間だけが違う。社員の名簿などの候補が配られている。
- 解法: 候補のユーザー名ごとに、同じパスワードで複数回ログインを試し、応答時間の中央値を比べる。明らかに遅い名前が、存在するユーザー。
- 道具: Python の requests と time.perf_counter、または curl の `-w '%{time_total}'`。
- 落とし穴: ネットワークの揺らぎで 1 回の測定ではずれる。1 人につき 3〜5 回測り、中央値で比べる。並列で送ると時間が混ざるので、順に送る。
- 出典: SECCON Beginners CTF 2020 Spy: https://qiita.com/kusano_k/items/501b6e2cc73c194cc4f2 ／ 別の writeup: https://qiita.com/karma0106/items/bf6caf7c3268b1e57770

### [Web] 将来の記事 ID を予測して、まだない記事を先に埋め込む
- 見分け方: 記事や投稿の ID が、MD5(ユーザー名 + 分単位の時刻 + 題名) のように、こちらが計算できる値でできている。別の記事を埋め込む機能がある。
- 解法: 次の何分かに投稿したときの ID を先に計算し、その ID を埋め込む記事を作る。その時刻に XSS を含む記事を投稿すると、検査済みの記事に後から XSS が入る。admin に報告して cookie を盗む。
- 道具: Python の hashlib、サーバーの Date ヘッダで時刻を合わせる。
- 落とし穴: サーバーの時刻とタイムゾーン（JST か UTC か）がずれていると ID が合わない。前後 1〜2 分の分も用意しておく。
- 出典: SECCON Beginners CTF 2019 Himitsu: https://qiita.com/kusano_k/items/c1c7ebec353d0bfdf1eb

### [Web] CSP が許可している CDN にある古い AngularJS で CSP を越える（既存「CSP があるページの XSS」への補足）
- 見分け方: CSP の `script-src` に `cdnjs.cloudflare.com` や `ajax.googleapis.com` などの CDN が丸ごと許可されている。
- 解法: 許可された CDN から古い AngularJS（1.x）を読み込み、`ng-app` と、テンプレートの式によるサンドボックス脱出（`{{constructor.constructor('…')()}}` など、版ごとのペイロード）で任意の JavaScript を動かす。cookie を外に送る。
- 道具: AngularJS の版ごとのサンドボックス脱出の一覧（PortSwigger の XSS cheat sheet）。
- 落とし穴: AngularJS 1.6 以降はサンドボックスがないので、ペイロードがむしろ短くなる。`strict-dynamic` や nonce があると、この方法は使えない。
- 出典: SECCON Beginners CTF 2019 Secure Meyasubako: https://qiita.com/kusano_k/items/c1c7ebec353d0bfdf1eb

### [Web] Rails の Accept ヘッダでファイルを読む（CVE-2019-5418）→ secret_key_base で暗号化 cookie を戻す（既存「署名だけで暗号化されていない cookie を読む」への補足）
- 見分け方: Rails のアプリで、`render file:` を使うページがある。cookie が `--` で 2 つか 3 つに分かれている（暗号化されている）。
- 解法: `Accept: ../../../../../../etc/passwd{{` のヘッダで任意のファイルを読む。`config/secrets.yml` や `config/master.key`（Rails 5.2 以降は credentials）から secret_key_base を取る。それを使って、AES-256-GCM（または CBC と HMAC）で暗号化された cookie を復号する。
- 道具: curl、Ruby の ActiveSupport::MessageEncryptor（手元の sandbox で）か、Python で鍵の導出（PBKDF2、塩は "authenticated encrypted cookie"）を再現する。
- 落とし穴: 鍵の導出の塩と回数（1000 回）、鍵の長さは、Rails の版で違う。版を Gemfile.lock で確かめる。
- 出典: SECCON Beginners CTF 2019 katsudon-okawari: https://qiita.com/kusano_k/items/c1c7ebec353d0bfdf1eb

### [Web] CDN や API Gateway の前段の認証を、裏の本体（origin）に直接送って回避する
- 見分け方: CloudFront などの CDN で Basic 認証をしている。エラーの応答やヘッダに、本体の API Gateway のホスト名（`*.execute-api.*.amazonaws.com`）や Lambda の名前が漏れている。
- 解法: 漏れたホスト名に直接リクエストを送り、CDN の認証を通らずに本体にたどり着く。AWS の鍵が配られている場合は、`aws sts get-caller-identity` で誰かを確かめ、許可された操作（`lambda get-function` など）を順に試してコードを取る。
- 道具: curl、AWS CLI（与えられた鍵だけを使う）。
- 落とし穴: 配られていない鍵や、問題の範囲外のアカウントには触れない。CDN の Host ヘッダの検査だけを越える問題もある。
- 出典: WaniCTF 2021 spring CloudFront Basic Auth: https://qiita.com/kusano_k/items/40891d97a7a299e4f858 ／ WaniCTF 2023 Lambda（IAM の権限を調べて Lambda のコードを取る）: https://qiita.com/kusano_k/items/b63cc22c38cbf172f79d

### [Crypto] 圧縮してから暗号化する → 暗号文の長さで中身を当てる（CRIME 型の圧縮オラクル）
- 見分け方: サーバーが「入力 + flag」（またはその逆）を zlib などで圧縮してから暗号化し、暗号文か、その長さを返す。ストリーム暗号（RC4、CTR）なので長さが保たれる。
- 解法: 既知の接頭辞の後に 1 文字の候補を付けて送る。flag と一致する候補は、圧縮で重複として縮むので暗号文が短くなる。一番短くなった文字を採用し、1 文字ずつ進める。
- 道具: Python の zlib で手元に同じ仕組みを作り、確かめてから問い合わせる。
- 落とし穴: ハフマン符号のビット単位の差で、長さが同じになる候補が複数出る。候補の後ろに、圧縮されない詰め物（ランダムな文字）を付けて差を出す。2 文字ずつ試すことも考える。
- 出典: InterKosenCTF 2020 No pressure: https://qiita.com/kusano_k/items/f0774d1fd0aa0ee8f72f

### [Crypto] 10 進の末尾の桁だけが分かる（mod 10^k で逆元がない → 5^k に落とす）
- 見分け方: `str(m * 2**N).endswith(...)` や、`pow(m, e, 10**k)` のように、10 進の下 k 桁だけが与えられる。掛けている数が 2 や 5 を含む。
- 解法: 10^k = 2^k × 5^k なので、2^N には mod 10^k の逆元がない。式を mod 5^k に落とすと 2 の逆元があるので、m ≡ c × (2^N)^(-1) (mod 5^k) で m を出す。5^k が m の上限より大きければ、そのまま答え。足りなければ、mod 2^k の情報と CRT で合わせる。
- 道具: Python の `pow(x, -1, m)`。
- 落とし穴: 10 進の文字列の末尾が「0 で始まる」場合は、桁数を数え間違える。k を、与えられた文字列の長さで正確に取る。
- 出典: TSG CTF 2020 Beginner's Crypto: https://ctftime.org/writeup/22197

### [Misc] 制限シェル（rbash、自作のシェル）は、ssh のコマンド指定で飛ばす／別の名前のシンボリックリンクで名前の検査を越える
- 見分け方: ssh でログインすると、制限されたシェル（rbash、自作の pash など）が起動する。setuid のプログラムが、ファイル名に `flag` を含むかどうかで読むのを拒否する。
- 解法: (1) `ssh user@host 'cat /home/user/flag'` や `ssh -t user@host sh` のように、ログインシェルを通さずにコマンドを実行させる（`.bashrc` の中で制限をかけている場合に効く）。(2) 書き込める場所（/tmp）に、読みたいファイルへの別の名前のシンボリックリンクを作り、setuid のプログラムにはその名前を渡す。ksnctf の Proverb では、/tmp に作ったディレクトリにプログラムと flag のリンクを置いた。
- 道具: ssh、`ln -s`、`mktemp -d`。
- 落とし穴: `ForceCommand` が sshd に設定されていると、(1) は効かない。setuid のプログラムが `O_NOFOLLOW` か `realpath` で検査している場合、(2) は効かない。
- 出典: InterKosenCTF 2020 pash: https://qiita.com/kusano_k/items/f0774d1fd0aa0ee8f72f ／ ksnctf Proverb: https://taishi8117.github.io/2015/10/22/ksnctf-proverb

### [Rev/Forensics] ELF ヘッダの EI_CLASS や EI_DATA が壊されていて、file や gdb が開けない
- 見分け方: `file` の結果が「ELF 64-bit MSB」なのに x86-64 用、`readelf` がエラーを出す、実行すると `Exec format error` になる。
- 解法: 先頭 16 バイト（e_ident）を見る。EI_CLASS（5 バイト目、1 が 32 ビット、2 が 64 ビット）と EI_DATA（6 バイト目、1 がリトルエンディアン、2 がビッグエンディアン）を、e_machine（x86-64 なら 0x3E）と合うように直す。直したら、普段どおり読む。
- 道具: xxd、`printf '\x01' | dd of=bin bs=1 seek=5 conv=notrunc`、readelf。
- 落とし穴: e_machine のフィールド自体も、壊されたエンディアンで読むと値が変わる。e_phoff や e_shoff（プログラムヘッダやセクションヘッダの位置）も壊されていないか確かめる。
- 出典: InterKosenCTF 2020 in question: https://qiita.com/kusano_k/items/f0774d1fd0aa0ee8f72f

### [Rev] PostScript（Ghostscript）で書かれたスタックマシンの検査
- 見分け方: 配布ファイルが `.ps` か `%!PS` で始まるテキスト。`gs` で実行すると数値の列を出す。
- 解法: PostScript はスタック言語なので、`==` や `pstack` を途中に入れて、スタックの中身を出させる。1 文字ずつ出力が決まる変換なら、既知の出力と比べて 1 文字ずつ総当たりする。SECCON Beginners 2020 の ghost はこの型。
- 道具: Ghostscript（`gs -dNODISPLAY -dBATCH`、sandbox の中で）。
- 落とし穴: `-dSAFER` を付けずに実行すると、ファイル操作の命令が通る。配布された .ps は、必ず sandbox の中で `-dSAFER` を付けて動かす。
- 出典: SECCON Beginners CTF 2020 ghost: https://qiita.com/kusano_k/items/501b6e2cc73c194cc4f2

### [Network] HTTP/2 の平文（h2c）の pcap を Wireshark でデコードさせる
- 見分け方: TCP の 80 番などで、`PRI * HTTP/2.0` の接続の前置き（preface）や、`Upgrade: h2c` がある。Wireshark では、データが TCP のままで、HTTP として表示されない。
- 解法: Wireshark で該当のストリームを右クリックし、「Decode As…」で HTTP2 を選ぶ。`http2.header.name` や `http2.header.value` で絞り、独自のヘッダや本文から flag を探す。
- 道具: Wireshark、tshark（`-d tcp.port==8080,http2`）。
- 落とし穴: HPACK の動的テーブルは、接続の最初からたどらないと復元できない。pcap が途中から始まっていると、ヘッダの一部が読めない。
- 出典: SECCON Beginners CTF 2022 H2: https://qiita.com/flour/items/91d0c32be2d3446d868f

### [Misc] Manchester 符号と ASK（振幅偏移変調）の波形をビットに戻す
- 見分け方: 0 と 1 の列で、「01」と「10」の組しか出てこない（Manchester）。音声や数値の列で、振幅が 2 種類の値の間を行き来し、一定のサンプル数ごとに切り替わる（ASK）。
- 解法: Manchester は 2 ビットずつ区切り、「01」を 0、「10」を 1 と読む（流儀によって逆）。ASK は、1 ビットのサンプル数（例: 31）を見つけてから、その区間の平均か多数決で 0 と 1 を決める。どちらも、最後にバイト列に直して ASCII で読む。
- 道具: Python と numpy、Audacity（波形を見て 1 ビットの長さを測る）。
- 落とし穴: Manchester の区切りの位置が 1 ビットずれると、「00」や「11」が出る。出たら区切りを 1 つずらす。IEEE 802.3 と G.E. Thomas の流儀で 0 と 1 が逆になる。
- 出典: WaniCTF 2021 spring Manchester と ASK: https://qiita.com/kusano_k/items/40891d97a7a299e4f858

### [Forensics] AutoHotkey のスクリプト（.ahk）から、入力されたパスワードを組み立てる
- 見分け方: 配布物に `.ahk` があり、`::abc::` や `:*:` で始まる行がある（ホットストリング、打った文字列を別の文字列に置き換える定義）。
- 解法: ホットストリングは「左の略語を打つと右の文字列に置き換わる」定義なので、スクリプトの処理を手で追い、最終的に入力される文字列（zip のパスワードなど）を組み立てる。`Send` の特殊キー（`{Enter}`、`+` が Shift、`^` が Ctrl）も読む。
- 道具: テキストエディタ。AutoHotkey の文書。
- 落とし穴: ホットストリングの `*`（終わりの文字を待たない）や `?`（単語の途中でも発動）のオプションで、置き換えの起きる位置が変わる。
- 出典: WaniCTF 2021 spring secure document: https://qiita.com/kusano_k/items/40891d97a7a299e4f858

---

## C. 大会ごとの出題の傾向（どの型が出やすいか）

### [全般] CpawCTF（常設、Level 1〜3）の出題の傾向
- 見分け方: flag の形式が `cpaw{...}`。Level 1 は 1 つの道具で 1 回の操作、Level 2 は 2 段、Level 3 は既知の攻撃を 1 つ当てる。
- 解法: Level 1: シーザー（Q6）、`file` で ELF や Word の形式を当てる（Q7、Q8）、HTML のソース（Q9）、EXIF の GPS から川の名前（Q10、ヘボン式に注意）、pcap（Q11）、SHA-1 をオンラインで引く（Q12）、並べ替え（Q14）。Level 2: 画像の隅のモールス（Q13）、レスポンスヘッダ（Q15）、HTTP の pcap から HTML と JS を戻す（Q16）、作者のゲームのアカウントの OSINT（Q17）、pcap に混ぜた囮の文字列を消して grep（Q18）、zip の正体が OpenDocument（Q19）、鍵が 0〜15 の並べ替え暗号の総当たり（Q20）、strings で済む ELF（Q21）、ログインの SQLi（Q22）。Level 3: XOR の ELF（Q23）、SQLi の 2 段目（Q24）、CRT（Q26）、平文の FTP の認証情報（Q28）、RSA の共通の法と Polybius（Q29）。
- 道具: 既存のカード（シーザー、EXIF、SQLi、CRT、共通の法、平文の認証情報）がそのまま使える。
- 落とし穴: 地名やゲーム名など、日本語の知識が要る問題がある。英語の表記の揺れ（ヘボン式）で誤答しやすい。
- 出典: Level 1: https://qiita.com/shuki/items/5c71ba2d1e62e79b486d ／ Level 2: https://zenn.dev/mattsunkun/articles/646ea8cc727dae ／ Level 3: https://zenn.dev/mattsunkun/articles/55c517ae0cb4ec

### [全般] ksnctf（常設）の初級の問題と、対応する型
- 見分け方: 問題の一覧（36 問）。初級は 20〜150 点くらい。
- 解法: Easy Cipher（ROT13）、Onion（Base64 を何度も戻すと最後に uuencode が出る）、Basic is secure?（pcap の Basic 認証）、Digest is secure!（HA1 の再利用、本ファイルのカード）、Villager A（書式文字列で GOT の書き換え）、Proverb（setuid とシンボリックリンク、本ファイルのカード）、Login（SQLi）、Simple Auth（strcmp に配列）、KanGacha（長さ拡張攻撃）、Double Blind（docx の XML）、ZIP de kure（zip の既知平文攻撃）、Sherlock Holmes（Perl の open にパイプ）。
- 道具: 既存のカードの大半がそのまま使える。
- 落とし穴: Onion の最後の層は Base64 ではなく uuencode（`begin 666 ...` で始まる）。Base64 だけを繰り返すスクリプトだと、そこで止まる。多段エンコードの判定に、uuencode、xxencode、BinHex を入れておく。
- 出典: 問題の一覧: https://gist.github.com/elliptic-shiho/ecfeb50a45efabc90741 ／ Villager A: https://taishi8117.github.io/2015/10/20/ksnctf-villager-A ／ Onion: https://zenn.dev/cork/articles/ksnctf-onion

### [全般] SECCON Beginners CTF 2019〜2022 と WaniCTF 2020〜2023 の warmup・Beginner の型
- 見分け方: 「[warmup]」「Beginner」の印。1 問に 1 つの技術。WaniCTF の Pwn は 01、02 … と番号順に難しくなる。
- 解法: よく出るもの: zlib と Base64 の繰り返し（2019 So Tired）、rot13 と base64 の交互（2020 R&B）、strcmp の直前の gdb（2019 Seccompare）、ret2win（スタックを揃えるため push rbp を飛ばす、2020 Beginner's Stack）、PNG の切り出し（2019 containers）、8 進の hexdump を戻して gzip を展開（2019 Dump）、ping のコマンドインジェクション（2022 Util）、LaTeX の `\input`（2022 textex）、Python の help()（2022 hitchhike4b）、IndexedDB を開発者ツールで見る（WaniCTF 2023）、数値を bytes に戻す（WaniCTF 2021 Simple conversion）、アフィン暗号の総当たり（WaniCTF 2021 Easy）。
- 道具: 既存のカードの基本の型でほぼ足りる。
- 落とし穴: 初級でも、Pwn の Beginner には問題文やサーバーの出力にヒント（スタックの図など）が付いていることが多い。その出力をそのまま使う。
- 出典: SECCON Beginners CTF 2019: https://qiita.com/kusano_k/items/c1c7ebec353d0bfdf1eb ／ 2020: https://qiita.com/kusano_k/items/501b6e2cc73c194cc4f2 ／ WaniCTF 2023: https://qiita.com/kusano_k/items/b63cc22c38cbf172f79d

### [全般] TokyoWesterns CTF の warmup の型
- 見分け方: 「warmup」の印が付いた 50〜120 点の問題。
- 解法: 2018 SimpleAuth（PHP の parse_str で変数を上書き、既存カードあり）、2018 scs7（接続ごとに変わる 59 進の換字を、オラクルで対応表を作って戻す。既存カードあり）、2018 mondai.zip（入れ子の暗号化 zip で、層ごとにパスワードの見つけ方が違う: ファイル名、ICMP のペイロードの長さを文字コードとして読む、単語表の総当たり、ファイル名の MD5 を引く、README のヒントで短い総当たり）。
- 道具: Python の zipfile、tshark。
- 落とし穴: mondai.zip のように、1 つの問題の中で型が層ごとに変わる。1 層解けたら、次の層は別の型だと考える。
- 出典: TokyoWesterns CTF 4th 2018: https://qiita.com/koki-sato/items/bf8c9fd0a6ac96d0fd83

### [全般] InterKosenCTF・Harekaze・TSG の初級〜中級の型
- 見分け方: InterKosenCTF は、warmup、easy、medium、hard、lunatic と難易度を表示する。Harekaze mini は初心者向け。TSG LIVE! は 75 分ほどの短い大会。
- 解法: InterKosenCTF 2020: 配列の添字の検査がない関数ポインタの表（babysort、既存カードあり）、記録の pcap からブラインド SQLi の答えを戻す（limited）、4 択を 11 回の総当たり（harmagedon）、同じ平文と互いに素な e の 2 つの暗号文（ciphertexts、既存カードあり）。Harekaze mini 2020: Nim のゲームの配列の外への添字（nm-game-extreme）、書式文字列でループの回数を書き換える（kodama、既存カードあり）、添字の余りで加算、減算、XOR を切り替える検査を逆にたどる（easy-flag-checker）。TSG LIVE! 2020: php://filter で出力の検閲をすり抜ける、自作の 64 ビットのハッシュの原像を z3 で出す（HashedRotato）。
- 道具: z3、pwntools、Python。
- 落とし穴: TSG LIVE! は時間が短いので、z3 や angr に投げられるものはすぐ投げる。
- 出典: InterKosenCTF 2020: https://qiita.com/kusano_k/items/f0774d1fd0aa0ee8f72f ／ Harekaze mini CTF 2020: https://gist.github.com/x0nu11byt3/ddb3e6d4668d88b5f149affe369b23b5 ／ TSG LIVE! CTF 2020: https://st98.github.io/diary/posts/2020-09-21-tsg-live-ctf.html

---

## 集計

- A. 日本語・日本文化に特有の型: 20 件
- B. 未収集の大会に出た型・補足: 23 件
- C. 大会ごとの傾向: 5 件
- 合計: 48 件（うち、既存カードへの補足は 8 件）

収集できなかったもの: ksnctf の Crawling Chaos、G00913、CpawCTF の Level 3 の後半（Q30 以降）、セキュリティ・キャンプや SecHack365 の応募課題、ctf4b の地方大会、DaVinciCTF は、検索で具体的な writeup を確認できなかった。
