# AlpacaHack B-SIDE の解法パターン（2026-11-29 に解いた 20 問）

作成日: 2026-11-29。METIS で解いて公式に正解した問題から、再利用できる型を抜き出した。flag の値は書いていない。
各問の詳細は writeups/alpacahack-b-side/ の write-up にある。

### [Crypto] 固定長の CRC 原像を GF(2) の連立一次方程式で作る
- 見分け方: CRC（多項式は任意、256 ビットでもよい）の値を一致させる入力を作らせ、文字種と長さだけが制約されている
- 解法: 長さを固定すると CRC は入力ビットのアフィン関数になる。1 ビットだけ違う 2 文字を各位置の選択肢にすれば、文字種の制約を守ったまま線形代数で目標値に合わせられる。
- 実例: 512 文字の英数字で、指定された CRC-32 と CRC-256 の値を作る原像問題。長さを固定すると CRC は GF(2) 上のアフィン写像になるので、連立一次方程式で解ける。
- 出典: https://alpacahack.com/daily-bside/challenges/crc-256 （AlpacaHack B-SIDE CRC-256、writeups/alpacahack-b-side/）

### [Crypto] S-box の衝突による等値類で AES のラウンド鍵バイトを特定する
- 見分け方: S-box（または逆 S-box）が公開されたランダム写像で、1 バイトだけ変えた問い合わせを何度も送れる
- 解法: S-box が全単射でないと、入力 x^k が衝突する 2 つの x は同じ出力になる。応答の等値類を公開写像の等値類と比べれば k が決まる。
- 実例: 逆 S-box をランダムな写像に差し替えた AES の復号オラクルから、衝突の等値類を手掛かりに最終ラウンド鍵を 1 バイトずつ復元する。
- 出典: https://alpacahack.com/daily-bside/challenges/hennessy （AlpacaHack B-SIDE Hennessy、writeups/alpacahack-b-side/）

### [Crypto] 多項式の有限差分の gcd で伏せられた法を復元する
- 見分け方: 等間隔の x で多項式の値が mod P で与えられ、P が公開されていない
- 解法: 次数 d の多項式の値の d+1 階差分は 0 になる。法が伏せられていれば差分は法の倍数なので、複数の差分の gcd で法が求まる。
- 実例: 法 P が伏せられた 2 次多項式の秘密分散。シェアの 3 階差分が P の倍数になることから P を求め、ラグランジュ補間で秘密を戻す。
- 出典: https://alpacahack.com/daily-bside/challenges/missing-piece （AlpacaHack B-SIDE missing ✌️、writeups/alpacahack-b-side/）

### [Crypto] 低密度ナップサックを格子基底縮約（LLL/BKZ）で解く
- 見分け方: 部分和の目標値と重みが公開され、重みのビット長が要素数より十分大きい
- 解法: 重みが大きく要素数に対して密度が低い部分和問題は、CJLOSS 型の格子の最短ベクトルに 0/1 解が現れる。小数の重みは一定倍して整数化すればよい。
- 実例: 100 個の実数の重みからなるナップサック暗号。10^180 倍して整数化すると低密度の部分和問題になり、格子基底縮約で解ける。
- 出典: https://alpacahack.com/daily-bside/challenges/iwashi （AlpacaHack B-SIDE iwashi、writeups/alpacahack-b-side/）

### [Crypto] 4p-1 = DV^2 の素因数を CM 曲線で分解する（Cheng の 4p-1 法）
- 見分け方: RSA の素数生成が p = (D·V^2+1)/4 のような特殊形をしている（D は 3 など小さい）
- 解法: 4p = 1 + D·V^2 なら、判別式 -D の CM 曲線のどれかの位数が p になる。mod n で [n]P を計算すると、逆元が取れない箇所で p が現れる。
- 実例: 素数 p が 4p = 1 + 3V^2 の形をしていた。CM 判別式 -3 の楕円曲線を使う Cheng の 4p-1 法で n を素因数分解した。
- 出典: https://alpacahack.com/daily-bside/challenges/life-is-probably-full-of-bugs （AlpacaHack B-SIDE Life is probably full of bugs、writeups/alpacahack-b-side/）

### [Crypto] Boneh-Durfee で d < n^0.292 の RSA を破る
- 見分け方: d が n^0.25 より大きく n^0.292 より小さい（Wiener 攻撃では解けない）
- 解法: ed = 1 + k(n+1-(p+q)) を mod e の 2 変数多項式とみなし、小さい根 (k, -(p+q)) を格子で求める。パラメータ m, t を上げると上限に近づく。
- 実例: 秘密指数 d が n^0.269 程度と小さい RSA。Wiener の範囲は超えるが Boneh-Durfee の 0.292 未満なので、格子で d を求められる。
- 出典: https://alpacahack.com/daily-bside/challenges/re-small-d （AlpacaHack B-SIDE Re:Small d、writeups/alpacahack-b-side/）

### [Crypto] 既知の線形変換を含む小さい e の RSA を Coppersmith で解く
- 見分け方: e が小さく、平文が既知の定数と未知の短い秘密の線形結合になっている
- 解法: m = A·x + B（A, B は既知）なら (A·x+B)^e - c の小さい根を求めればよい。根の上限は n^(1/e)。既知の接頭辞と接尾辞を外すと未知部分が小さくなる。
- 実例: e = 7、n は 4096 ビット。平文はフラグを含む既知の線形変換 m = A·x + B なので、Coppersmith 法で x を求められる。
- 出典: https://alpacahack.com/daily-bside/challenges/re-small-e （AlpacaHack B-SIDE Re:Small e、writeups/alpacahack-b-side/）

### [Rev] マルウェアの送信データを埋め込み鍵で復号する
- 見分け方: 暗号化して外部へ送るバイナリと、その通信の pcap が両方配られている
- 解法: BCrypt などの暗号 API の呼び出しを追うと鍵とモード、IV の置き場所が分かる。通信の pcap があれば静的解析だけで送信内容を復元できる。
- 実例: Windows のインフォスティーラーを模したバイナリと通信の pcap。POST の本体は AES-128-CBC で暗号化された Web カメラ画像で、鍵はバイナリに埋め込まれている。
- 出典: https://alpacahack.com/daily-bside/challenges/stealerusk （AlpacaHack B-SIDE Stealerusk、writeups/alpacahack-b-side/）

### [Crypto] MT19937 の状態を逆算して過去の出力を求める
- 見分け方: 連続する 624 個の 32 ビット出力が得られ、それより前の出力を問われる
- 解法: twist の式は x[n] の上位 1 ビットと x[n+1] の下位 31 ビットだけを使う。連続する出力から 2 本の式を立てれば、見えていない過去の状態語も復元できる。
- 実例: Python の MT19937 の出力 624 個から内部状態を復元し、未来の出力と、見せられる前の過去の出力を当てる。
- 出典: https://alpacahack.com/daily-bside/challenges/the-past-or-the-future （AlpacaHack B-SIDE The past or the future?、writeups/alpacahack-b-side/）

### [Crypto] twist の整合性で MT19937 の出力列を見分ける
- 見分け方: 624 個以上の 32 ビット値の並びが MT19937 由来かどうかを判定させる
- 解法: MT19937 の連続出力は状態語の間に twist の線形関係を持つ。untemper した値でその関係を 1 本確かめれば、真の乱数列とほぼ確実に区別できる。
- 実例: 提示される 624 個の値の並びが MT19937 の連続出力か、ただの乱数かを 300 回当てる。
- 出典: https://alpacahack.com/daily-bside/challenges/is-this-twisted （AlpacaHack B-SIDE Is this Twisted?、writeups/alpacahack-b-side/）

### [Crypto] nonce を使い回した Poly1305 で r を求めてタグを偽造する
- 見分け方: 同じ鍵と nonce で、選んだメッセージのタグを 2 回以上得られる
- 解法: 鍵と nonce が同じなら s は共通なので、2 つのタグの差は r の 1 次式になる。clamp の固定ビットで繰り上がりの候補を絞れる。
- 実例: 同じ鍵と nonce で Poly1305 のタグを 2 回もらえる。2 つのタグの差から r を求め、admin=true のタグを偽造する。
- 出典: https://alpacahack.com/daily-bside/challenges/lets-polypoly （AlpacaHack B-SIDE Let's PolyPoly!、writeups/alpacahack-b-side/）

### [Misc] 書き込める .git/config の clean フィルタでファイルを blob に取り込む
- 見分け方: リポジトリ内の任意のパス（.git を含む）に書けて、アプリが git add/commit/reset を実行する
- 解法: clean フィルタはステージング時に任意のコマンドを実行し、その出力を blob にする。reset や checkout で作業ツリーに戻せば中身を読める。
- 実例: ノートを git で管理するアプリ。.git/config を書けるので clean フィルタでフラグを blob に取り込み、undo で作業ツリーに戻して読む。
- 出典: https://alpacahack.com/daily-bside/challenges/git-note （AlpacaHack B-SIDE Git Note、writeups/alpacahack-b-side/）

### [Misc] シェルごとの引用規則の違いで shlex.quote を抜ける
- 見分け方: POSIX 向けにエスケープした文字列を、fish など規則の違うシェルに渡している
- 解法: shlex.quote は POSIX sh の規則で引用する。fish は単一引用符内の \' と \\ をエスケープとして解釈するので、同じ文字列でも引用の終わる位置がずれる。
- 実例: 入力を Python の shlex.quote で囲んで fish -c に渡す。fish は単一引用符の中の \' をエスケープとして扱うので、引用から抜け出せる。
- 出典: https://alpacahack.com/daily-bside/challenges/uouo-fish-jail （AlpacaHack B-SIDE UOUO FISH JAIL、writeups/alpacahack-b-side/）

### [Misc] 削除済みファイルの内容を実行中プロセスのメモリから回収する
- 見分け方: 秘密を読み込んだプロセスが生きたまま、同じユーザーのシェルが得られる
- 解法: ファイルを消しても、読み込んだプロセスのメモリには値が残る。同じユーザーなら /proc/PID/maps と /proc/PID/mem でヒープを読み、オブジェクトの形（長さなど）で候補を絞れる。
- 実例: 秘密鍵を読み込んだ後に rm * でファイルを消し、シェルを渡す。鍵は Python プロセスのヒープに 32 バイトの bytes として残っている。
- 出典: https://alpacahack.com/daily-bside/challenges/vanished （AlpacaHack B-SIDE vanished、writeups/alpacahack-b-side/）

### [Misc] 作った瞬間にファイルが入る仮想ファイルシステムのディレクトリ
- 見分け方: 新しいディレクトリが空でないことを求められ、root で書き込める cgroup などの仮想ファイルシステムがある
- 解法: cgroupfs（cgroup v2）では mkdir すると cgroup.procs などの制御ファイルが自動で作られる。sysfs や configfs にも似た挙動がある。
- 実例: os.mkdir で作ったディレクトリに通常ファイルがあればフラグが出る。privileged コンテナなので cgroup v2 の下に作れば、制御ファイルが自動で現れる。
- 出典: https://alpacahack.com/daily-bside/challenges/new-directory （AlpacaHack B-SIDE New Directory、writeups/alpacahack-b-side/）

### [Pwn] 長さを指定できる memset で 1 バイトずつスタックを組み立てる
- 見分け方: memset の長さと値を利用者が決められ、バッファの内容を表示できる
- 解法: memset は同じバイトしか書けないが、長さを 1 ずつ減らしながら末尾から書けば任意のバイト列になる。カナリアの NUL を潰して puts すれば先にカナリアを漏らせる。
- 実例: memset(buf, c, n) の n を自由に指定でき、スタック上の buf[100] から溢れる。1 バイトずつ書き戻してカナリアを保ったまま戻り先を win にする。
- 出典: https://alpacahack.com/daily-bside/challenges/memset-note （AlpacaHack B-SIDE memset note、writeups/alpacahack-b-side/）

### [Web] 入れ子の __toString と警告メッセージでファイル内容を漏らす
- 見分け方: unserialize に任意の値を渡せ、__toString でファイルを読むクラスがあり、display_errors が有効
- 解法: オブジェクトを別のオブジェクトのプロパティに入れると、__toString が連鎖して呼ばれる。内側で読んだ内容が外側のファイル名になれば、失敗時の警告に内容が出る。
- 実例: PHP の unserialize にユーザーの値をそのまま渡している。Icon の path に別の Icon を入れると、内側がフラグを base64 にした文字列になり、外側の file_get_contents の警告にそのまま表示される。
- 出典: https://alpacahack.com/daily-bside/challenges/resume-maker （AlpacaHack B-SIDE Resume Maker、writeups/alpacahack-b-side/）

### [Pwn] 関数の途中へ飛んで引数検査を飛ばす
- 見分け方: 戻り先を書き換えられ、目的の処理の前に引数の検査がある
- 解法: win(arg) が引数を検査してから execve するなら、検査の後の命令へ直接戻ればよい。参照されるスタックの位置に必要な値を置く。
- 実例: gets のスタックオーバーフロー。SROP 用のガジェットが用意されているが、win の途中（引数検査の後）へ飛べば検査を飛ばせる。
- 出典: https://alpacahack.com/daily-bside/challenges/simple-srop （AlpacaHack B-SIDE simple ROP?、writeups/alpacahack-b-side/）

### [Web] 無害化の後の切り詰めで属性を閉じさせない
- 見分け方: サニタイズ後に slice などで切り詰め、複数の出力が同じページに並ぶ
- 解法: サニタイズ後に長さで切ると、閉じていない属性やタグが残る。隣接する別の出力の文字列が属性値の続きとして解釈され、イベントハンドラを注入できる。
- 実例: DOMPurify で無害化した後に .slice(0, 255) で切り詰めている。属性の途中で切れるように長さを調整し、次の TODO の文字列を属性として解釈させる。
- 出典: https://alpacahack.com/daily-bside/challenges/todo-list （AlpacaHack B-SIDE TODO List、writeups/alpacahack-b-side/）

### [Web] path 付き Cookie で bot のリクエストを自分のセッションに向ける
- 見分け方: bot の閲覧ページで JS が動き、書き込み先がセッション Cookie で決まる
- 解法: より長い path の Cookie は同名の Cookie より先に送られる。httpOnly の Cookie があっても、path=/todos の Cookie を JS で設定すれば bot の POST を自分のセッションに記録させられる。
- 実例: DOMPurify で無害化した後に .slice(0, 255) で切り詰めている。属性の途中で切れるように長さを調整し、次の TODO の文字列を属性として解釈させる。
- 出典: https://alpacahack.com/daily-bside/challenges/todo-list （AlpacaHack B-SIDE TODO List、writeups/alpacahack-b-side/）

### [Pwn] fgets の上限ちょうどの長さで改行なしの入力を確定させる
- 見分け方: fgets の入力を書式文字列などで使い、改行や EOF を送りにくい
- 解法: fgets(buf, n) は n-1 バイト読むと改行なしで返り、末尾に NUL を書く。アドレスの 0x0a を避けたいときや、送信側を閉じられないときに使える。
- 実例: fgets(buf, 0x10) の書式文字列バグ。フラグのアドレスが表示されるので、%9$s とアドレスを 15 バイトに詰めて送る。
- 出典: https://alpacahack.com/daily-bside/challenges/fsb-202 （AlpacaHack B-SIDE fsb-202、writeups/alpacahack-b-side/）
