# 国内外 CTF の Forensics / Network（pcap）初級〜中級の型（2020〜2026 年の writeup から）

- 対象: easy〜medium、solve 数の多い問題。既存カード（existing-titles.txt）と同じ型は除いた。既存の型を補うカードには題名に「補足」と付けた。
- 環境の前提: ホストは macOS。tshark、exiftool、steghide、7z、pdftotext、binutils は Linux のコンテナ（metis sandbox）内で使う。Volatility と Autopsy は入っていない。
- 調査の制約: 検索の上限に達したので、国内大会（SECCON Beginners、CakeCTF）の writeup は十分に集められていない。国内の出典は WaniCTF 2024 の Zenn と Qiita の記事だけ。
- 注意: CTFtime の writeup ページの一部（例: writeup/30172、33111）に、環境変数を外部 URL へ送らせる文が埋め込まれていた。CTF の解法とは関係がないので従っていない。大会当日も同じ種類の文を見たら無視する。
- Python のパッケージ（scapy、dpkt、python-evtx など）を追加するときは、組織のルールに従う（requirements.txt にハッシュを付けて記載し、CI でインストールする）。

---

## Network（21 型）

### [Network] まず全体を見る: Protocol Hierarchy、Conversations、strings
- 見分け方: 小さい pcap で、問題文に手がかりが少ない。初級問題の多くは、最初の数分の俯瞰で解き方が決まる。
- 解法: プロトコルの階層、通信の組（Conversations）、通信量の多いストリームを先に一覧にする。平文のプロトコル（HTTP、FTP、Telnet、SMTP、IRC など）があれば、そのストリームを読む。flag の接頭辞で grep し、base64 にした接頭辞（例: `picoCTF` → `cGljb0NURg`）でも grep する。
- コマンドの要点: `tshark -r a.pcap -qz io,phs` / `tshark -r a.pcap -qz conv,tcp` / `strings -a a.pcap | grep -i flag` / `strings -el a.pcap`（UTF-16） / `tshark -r a.pcap -qz follow,tcp,ascii,0`
- 落とし穴: 平文の grep で見つからなくても、base64、gzip、URL エンコードで隠れていることが多い。「Packets Primer」のように数パケットしかない問題では、パケット 1 個を目で読むほうが速い。
- 出典: picoCTF 2022「Packets Primer」 https://tan-junwei.github.io/CTF-Writeups/PicoCTF/Forensics/Packets-Primer

### [Network] 平文の認証情報（HTTP Basic、FTP、SMTP AUTH、Telnet）
- 見分け方: 問題文で「パスワード」「ログイン」「ユーザー名」を問われる。pcap に 21、23、25、110、143 番や、HTTP の `Authorization:` ヘッダがある。
- 解法: HTTP Basic は `Authorization: Basic` の値を base64 で復号すると `user:pass` になる。FTP は `USER` と `PASS` のコマンドが平文で流れる。SMTP の `AUTH LOGIN` では、ユーザー名とパスワードが別々の base64 で流れる（`AUTH PLAIN` は `\0user\0pass` を base64 にしたもの）。Telnet は 1 文字ずつ送られるので、ストリームをまとめて読む。
- コマンドの要点: `tshark -r a.pcap -Y http.authorization -T fields -e http.authorization` / `tshark -r a.pcap -Y 'ftp.request.command in {"USER" "PASS"}' -T fields -e ftp.request.arg` / `tshark -r a.pcap -Y smtp -T fields -e smtp.req.parameter -e smtp.auth.username -e smtp.auth.password` / Telnet は `-qz follow,tcp,ascii,N`
- 落とし穴: Telnet ではサーバのエコーが重なって文字が二重に見える。クライアントから送られた側だけを読む。Backspace（`\x7f`、`\x08`）を反映しないと、パスワードを間違える。見つけた認証情報は、多くの場合「別の zip や暗号ファイルの鍵」として次の段で使う。
- 出典: SecurityValley CTF 2023「The Shark」 https://woyag.gitbook.io/blog/ctfs/2023/securityvalley/2023-06-04-the-shark / Root-Me「FTP - authentication」 https://pwnspirit.github.io/pwnotes/rootme/Network/FTP_authentication.html / HTTP Basic 認証の pcap 調査 https://infosecwriteups.com/investigating-http-basic-auth-attack-from-a-pcap-a-soc-analysts-walkthrough-8ece4fc3cb6f

### [Network] ログインの総当たりの中から成功した 1 回を見つける
- 見分け方: 同じ相手への認証の失敗が大量に続く（FTP の 530、HTTP の 401 や 200 のログイン失敗画面、SSH の短い接続の繰り返し）。問題文で「攻撃者が突破したパスワード」を問われる。
- 解法: 成功の応答（FTP の `230`、HTTP の `302` リダイレクトやセッション Cookie の発行、応答サイズが他と違う 1 件）を探し、その直前の要求のパスワードを読む。
- コマンドの要点: `tshark -r a.pcap -Y 'ftp.response.code==230'` / `tshark -r a.pcap -Y http.response -T fields -e frame.number -e http.response.code -e http.content_length | sort -k3 | uniq -c -f2` / 要求と応答の対応は `-e http.request_in`
- 落とし穴: SSH は暗号化されているので中身は読めない。接続の長さやパケット数で成功を推定するしかない。HTTP では、失敗でも 200 を返す実装が多いので、応答のサイズで区別する。
- 出典: LetsDefend「HTTP Basic Authentication」 https://w3nch.github.io/writeups/letsdefend/http-basics--auth/letsdefend-http-basic-authentication-analysis--pcap-investigation

### [Network] USB マウス（HID）のキャプチャから軌跡を描く
- 見分け方: `usb.transfer_type==0x01`（interrupt）で、1 回あたり 4〜8 バイトのデータが大量にある。デバイス記述子（`usb.idVendor` など）がマウスを示す。キーボードは既存カードを使う。
- 解法: 各レポートからボタンのバイトと、符号付きの X と Y の移動量を取り出す。移動量を累積して座標にし、ボタンを押している間の点だけを描くと文字が浮かぶ。
- コマンドの要点: `tshark -r a.pcap -Y 'usb.transfer_type==1 && usb.dst=="host"' -T fields -e usbhid.data`（古い形式では `-e usb.capdata`） / Python では `x=int.from_bytes(b[1:2],'little',signed=True)` で累積し、Pillow か matplotlib で描く。
- 落とし穴: レポートの形式は機種ごとに違う（先頭に Report ID が付く、X と Y が 12 ビットや 16 ビットなど）。描いた絵は上下や左右が反転していることが多い。複数のデバイスが混ざっていたら、`usb.device_address` で 1 台に絞る。ボタンが押された点だけを描かないと、線が全部つながって読めない。
- 出典: N0PSctf 2024 https://warlocksmurf.github.io/posts/n0psctf2024 / RaziCTF 2020「Long Battery Life」 https://ctftime.org/writeup/24540 / IrisCTF 2025（他大会の問題の解説を含む） https://abuctf.github.io/posts/IrisCTF2025

### [Network] USB メモリ（Mass Storage）の転送からファイルを取り出す
- 見分け方: `usbms` や `scsi` のプロトコルがあり、bulk 転送で大きいデータが流れている。`READ(10)` や `WRITE(10)` のコマンドがある。
- 解法: SCSI の WRITE（または READ）に続くデータを順に連結すると、FAT のイメージの一部や、ファイルそのもの（PNG、zip）になる。連結したものを binwalk や file で調べ、ディスクイメージならマウントするか 7z で展開する。
- コマンドの要点: `tshark -r a.pcap -Y 'usb.capdata && usb.data_len>64' -T fields -e usb.capdata | tr -d ':\n' | xxd -r -p > out.bin` / `binwalk out.bin`、`7z x out.bin`
- 落とし穴: キャプチャ時の転送の向き（IN と OUT）を間違えると、別のデータを連結してしまう。CBW と CSW（31 バイトと 13 バイトの制御用パケット）は除く。
- 出典: WaniCTF 2024「tiny_usb」 https://infosecwriteups.com/wanictf-2024-forensic-challenges-43d5ba370d98

### [Network] TFTP など UDP のファイル転送を取り出し、次のステガノへ進む（補足）
- 見分け方: UDP 69 番の通信があり、続いて大きい番号のポート同士で 512 バイトずつのブロックが流れる。既存の「HTTP / FTP のファイルを取り出す」を UDP の TFTP に広げた型。
- 解法: TFTP は Export Objects で取り出せる。取り出したファイル（手順書、bmp 画像、プログラム）が二段目の手がかりになる。例として、picoCTF 2021 では、手順書を ROT13 で復号すると steghide のパスフレーズが分かり、bmp から flag を取り出した。
- コマンドの要点: `tshark -r a.pcap --export-objects tftp,out/` / `steghide extract -sf picture.bmp -p PASS`
- 落とし穴: 取り出したファイルの中にパスフレーズの候補が複数ある。すべての画像に順に試す。steghide は bmp、jpg、wav、au にしか使えない（png は不可）。
- 出典: picoCTF 2021「Trivial Flag Transfer Protocol」 https://vivian-dai.github.io/PicoCTF2021-Writeup/Forensics/Trivial%20Flag%20Transfer%20Protocol / https://tan-junwei.github.io/CTF-Writeups/PicoCTF/Forensics/Trivial-Flag-Transfer-Protocol

### [Network] 平文のチャットに書かれた手順で、別のストリームの暗号ファイルを復号する
- 見分け方: TCP の平文の会話（nc を使ったチャットなど）で「このコマンドで復号して」「パスワードは〜」と書かれている。別のストリームで `Salted__` で始まるデータ（openssl enc の出力）や zip が送られている。
- 解法: 会話から復号のコマンド（例: `openssl des3 -d -salt -in file.des3 -out file.txt -k PASS`）とパスワードを読む。もう一方のストリームを raw で保存し、そのコマンドで復号する。
- コマンドの要点: `tshark -r a.pcap -qz follow,tcp,raw,N | tail -n +7 | head -n -1 | tr -d '\n=' | xxd -r -p > file.des3`（前後の区切り行を除く） / `openssl des3 -d -salt -in file.des3 -k PASS`
- 落とし穴: follow の出力には見出しと `===` の区切りが付くので、そのまま連結すると壊れる。新しい OpenSSL では、既定のハッシュの違いで復号に失敗することがある。その場合は `-md md5` を試す。
- 出典: picoCTF 2022「Eavesdrop」 https://ctftime.org/writeup/32854

### [Network] TLS の鍵ログが pcap の中や別の配布ファイルにある（補足）
- 見分け方: TLS の通信が中心で、配布物に `sslkeylog.txt` や `CLIENT_RANDOM` で始まる行のファイルがある。または、pcap の平文の通信（HTTP、FTP）で鍵ログのファイルそのものが送られている。既存カード「TLS 通信の復号（鍵ログ・弱い RSA 鍵）」の補足。
- 解法: 先に平文の部分から鍵ログを取り出し、それを tshark に渡して TLS を復号する。そのうえで HTTP の Export Objects を行う。
- コマンドの要点: `tshark -r a.pcap -o tls.keylog_file:keys.log -Y http -qz follow,http,ascii,0` / `tshark -r a.pcap -o tls.keylog_file:keys.log --export-objects http,out/` / 復号できたかは `-Y 'http || http2'` の件数で確認する。
- 落とし穴: HTTP/2 で通信していると、`http` のフィルタでは何も出ない（`http2` を使う）。QUIC（UDP 443）も同じ鍵ログで復号できる。鍵ログの改行が CRLF だと読み込まれないことがある。
- 出典: TryHackMe「Block」の解説（鍵の取り出しと復号の流れ） https://0xb0b.gitbook.io/writeups/tryhackme/2024/block

### [Network] DNS の問い合わせ名に分割したデータ（補足: 並べ方と重複）
- 見分け方: 同じドメインのサブドメインに、16 進や base32、base64 の長いラベルが続く。既存カード「ICMP / DNS など本来データを運ばないプロトコルへの埋め込み」の補足。
- 解法: 問い合わせ（`dns.flags.response==0`）だけを取り、ラベルを時刻順か、名前に含まれる通し番号の順に連結して復号する。TXT の応答に入っているもの、TTL を通し番号に使っているものもある。
- コマンドの要点: `tshark -r a.pcap -Y 'dns.flags.response==0 && dns.qry.name contains "evil"' -T fields -e dns.qry.name | awk -F. '{print $1}' | uniq` / TXT は `-e dns.txt` / 並べ替えに使う TTL は `-e dns.resp.ttl`
- 落とし穴: 再送で同じ問い合わせが 2 回出るので `uniq` で除く。ただし `sort -u` をかけると順序が壊れる。base32 は大文字に戻し、`=` の詰め物を補ってから復号する。
- 出典: DEDSEC CTF 2026「Broken Wire」 https://murugnn.github.io/dedsec2026-writeup/01-broken-wire.html

### [Network] SMB のファイルを Export Objects で取り出す（暗号化 SMB3 は鍵から）
- 見分け方: 445 番の `smb2` の通信があり、`Create Request` に文書や zip のファイル名が出る。
- 解法: 暗号化されていない SMB2 は、Export Objects でそのまま取り出せる。SMB3 で暗号化されている（`SMB2 Transform` ヘッダ）場合は、NTLMSSP の認証の値とユーザーのパスワード（または NT ハッシュ）からセッション鍵を計算し、Wireshark の SMB2 の設定に入れて復号してから取り出す。
- コマンドの要点: `tshark -r a.pcap --export-objects smb,out/` / `tshark -r a.pcap -Y 'smb2.cmd==5' -T fields -e smb2.filename`（Create） / 復号は `-o 'uat:smb2_seskey_list:"SESSION_ID","SESSION_KEY","",""'`
- 落とし穴: セッション ID は表示とバイト順が逆になっていることがある。セッション鍵の計算には、NTProofStr、ユーザー名、ドメイン、Encrypted Session Key が必要（次のカードと同じ値を使う）。
- 出典: HTB Business CTF 2022「Rogue」 https://tkh4ck.github.io/ctf/2022/htb-business/forensics/rogue / TryHackMe「Block」 https://0xb0b.gitbook.io/writeups/tryhackme/2024/block

### [Network] NTLMv2 の認証から hashcat 5600 の行を組み立てて解読する
- 見分け方: SMB、HTTP、LDAP などで `NTLMSSP_AUTH` がある。問題文で利用者のパスワードを問われる。
- 解法: `ntlmssp.ntlmserverchallenge`（Challenge のパケット）と、Auth のパケットのユーザー名、ドメイン、NTProofStr、残りの NTLMv2 Response を取り出す。`user::domain:challenge:ntproofstr:blob` の形に並べ、rockyou で hashcat の `-m 5600` にかける。
- コマンドの要点: `tshark -r a.pcap -Y ntlmssp -T fields -e ntlmssp.auth.username -e ntlmssp.auth.domain -e ntlmssp.ntlmserverchallenge -e ntlmssp.ntlmv2_response.ntproofstr -e ntlmssp.ntlmv2_response` / blob は ntlmv2_response の先頭 16 バイト（NTProofStr の部分）を除いた残り / `hashcat -m 5600 h.txt rockyou.txt`
- 落とし穴: Challenge と Auth は別のパケットにある。同じ TCP ストリームのものを組み合わせる。hashcat が使えない場合は、Python の hmac と hashlib の md4 で総当たりできる（OpenSSL 3 では md4 が無効なことがあるので、純 Python の MD4 を用意する）。
- 出典: HTB Sherlock「Noxious」（2024） https://0xdf.gitlab.io/2024/09/04/htb-sherlock-noxious.html / SwampCTF 2025「Muddy Water」 https://ctf-8.gitbook.io/vedved

### [Network] Kerberos の AS-REQ / AS-REP からハッシュを取り出して解読する
- 見分け方: 88 番の `kerberos` があり、`AS-REQ` の `PA-ENC-TIMESTAMP`（事前認証）や、事前認証のない `AS-REP` がある。
- 解法: 暗号の種類（etype）を見て hashcat のモードを選ぶ。AS-REQ の事前認証なら RC4 は 7500、AES256 は 19900。AS-REP Roasting なら 18200。ユーザー名、レルム、暗号文（`kerberos.cipher`）を取り出し、hashcat の形式に並べる。
- コマンドの要点: `tshark -r a.pcap -Y 'kerberos.msg_type==10' -T fields -e kerberos.CNameString -e kerberos.realm -e kerberos.etype -e kerberos.cipher` / 形式は `$krb5pa$18$user$REALM$cipher`（19900）、`$krb5asrep$23$user@REALM:...`（18200）
- 落とし穴: 最初の AS-REQ は事前認証なしで `KRB5KDC_ERR_PREAUTH_REQUIRED` が返る。暗号文があるのは 2 回目の AS-REQ。AES の場合、レルムは大文字で書き、ソルトの形式に注意する。AES のモードは RC4 よりずっと遅い。
- 出典: Cyber SEA Games 2025「SMB3overKerberos」 https://elijahchia.gitbook.io/ctf-blog/cyber-sea-games-2025/brazil-smb3overkerberos-network / TryHackMe「Directory」（2025） https://ibraheema05.github.io/personal-website/posts/tryhackme/directory-writeup.html

### [Network] Wi-Fi（WPA2-PSK）の 4-way handshake から鍵を解読して復号する
- 見分け方: 802.11 のキャプチャで、データフレームが暗号化されている。`eapol` のフレームが 4 つある。
- 解法: SSID と handshake を確かめ、辞書でパスフレーズを解読する。解読したパスフレーズと SSID を tshark に渡して 802.11 を復号し、中の HTTP や DNS を読む。問題によっては、パスフレーズそのものが答え。
- コマンドの要点: `tshark -r a.pcap -Y eapol` / `tshark -r a.pcap -Y wlan.fc.type_subtype==8 -T fields -e wlan.ssid` / `aircrack-ng -w rockyou.txt a.cap` / 復号は `tshark -r a.pcap -o wlan.enable_decryption:TRUE -o 'uat:80211_keys:"wpa-pwd","PASS:SSID"' -Y http`
- 落とし穴: aircrack-ng は pcapng を読めないことがあるので `editcap -F pcap` で変換する。aircrack-ng が無い場合は、hcxpcapngtool で hashcat の 22000 形式にするか、Python の `hashlib.pbkdf2_hmac('sha1', pw, ssid, 4096, 32)` で PMK を作り、MIC を照合する（遅いので候補が少ないときだけ）。辞書で見つからなければ、問題文の物語から候補を作る。
- 出典: picoCTF「WPA-ing Out」 https://tan-junwei.github.io/CTF-Writeups/PicoCTF/Forensics/WPA-ing-Out / RACTF 2020「Peculiar Packet Capture」 https://turnipsoup.github.io/ctfwriteups/2020/ractf-2020/peculiar_packet_capture

### [Network] Bluetooth のキーボード（HID）と BLE の ATT 書き込み
- 見分け方: `bthci_acl`、`btl2cap`、`btatt`、`bthid` などのプロトコルがある。btsnoop 形式（Android の `btsnoop_hci.log`）で配られることも多い。
- 解法: Bluetooth キーボードは、HID のレポートが USB と同じ 8 バイトの形式なので、既存の USB キーボードのカードと同じ表で文字に戻せる。BLE は、`ATT Write Request` の値を handle ごと、順に連結すると flag になることが多い（offset 付きの書き込みは offset の順に並べる）。
- コマンドの要点: `tshark -r btsnoop_hci.log -Y bthid -T fields -e bthid.data` / `tshark -r a.log -Y 'btatt.opcode==0x12 || btatt.opcode==0x16' -T fields -e btatt.handle -e btatt.offset -e btatt.value`
- 落とし穴: Bluetooth の HID は先頭に 1 バイト（`a1` など）が付くので、それを除いてから USB の表を当てる。ATT の handle が複数あるときは、文字が入っているものを選ぶ。
- 出典: rgbCTF 2020「PI 1: Magic in the Air」 https://klanec.github.io/rgbctf/2020/07/19/rgbctf-PI-1.html / pbCTF 2021「BTLE」 https://cpurcell31.github.io/2021/10/13/PBCTF-2021.html / https://ctftime.org/writeup/30871

### [Network] Bluetooth で送られた音声（A2DP の SBC）やファイル（OBEX）を取り出す
- 見分け方: `bta2dp`、`sbc`、`avdtp` がある（音声）。あるいは `obex`、`rfcomm` で大きいデータが流れる（ファイル）。
- 解法: 音声は、SBC のフレームを連結して `.sbc` にし、ffmpeg で wav に変換して聞く。ファイルは、OBEX の Body を連結し、先頭のゴミを除いて PNG などのマジックから始まるように切る。
- コマンドの要点: `tshark -r a.log -Y sbc -T fields -e bta2dp.codec ...`（環境によっては `-e data.data`） / `ffmpeg -f sbc -i out.sbc out.wav` / `tshark -r a.log -Y obex -T fields -e obex.header.value.byte_sequence`
- 落とし穴: SBC の取り出しでは、RTP のヘッダや AVDTP のヘッダが混ざる。tshark のフィールド名は版によって違うので、`tshark -G fields | grep -i sbc` で確かめる。
- 出典: BSides TLV 2022「Handsfree」 https://www.botanica.software/blog/unraveling-the-bluetooth-enigma-extracting-the-flag-from-bsides-tlv-2022-ctf

### [Network] Modbus/TCP の値（関数コード、レジスタ、コイル）に ASCII が入っている
- 見分け方: TCP 502 番の `modbus` がある。問題文に PLC、SCADA、工場、水処理などの言葉がある。
- 解法: 書き込み（関数コード 5、6、15、16）の値と、読み出し（3、4）の応答の値を時刻順に並べ、ASCII として読む。関数コードやユニット ID、トランザクション ID そのものに文字を入れた問題もある。
- コマンドの要点: `tshark -r a.pcap -Y modbus -T fields -e modbus.func_code -e modbus.reference_num -e modbus.regval_uint16 -e mbtcp.unit_id -e mbtcp.trans_id` / Python で `''.join(chr(v) for v in vals)`
- 落とし穴: 16 ビットのレジスタに 2 文字入っている場合は、上位と下位のバイトに分ける。502 以外のポートを使っていると Modbus と判定されないので、`-d tcp.port==5020,mbtcp` で指定する。ストリームが複数あり、flag が別のストリームにあることがある。
- 出典: CSAW CTF 2021「The Magic Modbus」 https://infosecstreams.github.io/csaw21/the-magic-modbus/ / Tenable CTF 2022 https://ctftime.org/writeup/34348

### [Network] MQTT の PUBLISH のトピックと本文
- 見分け方: TCP 1883 番（TLS なら 8883 番、WebSocket なら 80 番や 443 番の上）の `mqtt` がある。IoT やセンサーの設定の問題。
- 解法: `PUBLISH`（msgtype 3）のトピックと本文を時刻順に並べる。`CONNECT` のユーザー名とパスワードも平文で流れる。本文が base64 や 16 進なら復号する。接続先のブローカーが生きている問題では、`#` を購読すると、残っている retain のメッセージが届く。
- コマンドの要点: `tshark -r a.pcap -Y 'mqtt.msgtype==3' -T fields -e mqtt.topic -e mqtt.msg` / `tshark -r a.pcap -Y 'mqtt.msgtype==1' -T fields -e mqtt.username -e mqtt.passwd`
- 落とし穴: `mqtt.msg` は 16 進で出るので `xxd -r -p` で戻す。`$SYS/` のトピックはブローカーの情報で、隠しトピックの名前が分かることがある。ブローカーに接続するのは、運営が許可した接続先だけにする。
- 出典: HacktivityCon CTF 2020「IoT Itch」 https://dunsp4rce.github.io/HacktivityCon-CTF/internet-of-things/2020/08/02/IoT-Itch.html / TryHackMe「Bugged」 https://siunam321.github.io/ctf/tryhackme/Bugged

### [Network] ポートノッキングの順序（宛先ポートの並び）
- 見分け方: 応答のない SYN が、いろいろなポートに少しずつ送られた後、特定のポートへの接続が成功している。問題文に「knock」がある。
- 解法: 成功した接続の直前の SYN の宛先ポートを時刻順に並べる。その並びが答えのこともあり、各ポート番号を ASCII として読むと flag になる問題もある。ポートを開ける問題では、その順序で実際にノックする。
- コマンドの要点: `tshark -r a.pcap -Y 'tcp.flags.syn==1 && tcp.flags.ack==0' -T fields -e frame.time_relative -e ip.dst -e tcp.dstport` / scapy では `[p[TCP].dport for p in rdpcap('a.pcap') if TCP in p and p[TCP].flags=='S']`
- 落とし穴: ポートスキャンの SYN が混ざっていると並びが分からなくなる。送信元と宛先の組で絞る。UDP でノックする方式もある。ノックを実際に送るのは、許可された接続先だけにする。
- 出典: https://ctftime.org/writeup/25258 / https://connar.github.io/ctfwriteups/knockknock

### [Network] パケットの送信間隔（タイミング）に隠したビット
- 見分け方: 中身が同じパケットばかりで、データには意味がない。送信間隔が 2 種類（または数種類）の値に分かれる。
- 解法: 連続するパケットの時刻の差を計算し、しきい値で 0 と 1（または数種類の記号）に分ける。8 ビットずつにまとめて文字にする。
- コマンドの要点: `tshark -r a.pcap -Y icmp.type==8 -T fields -e frame.time_delta_displayed` / Python で `bits=''.join('1' if d>0.3 else '0' for d in deltas)` → `int(bits[i:i+8],2)`
- 落とし穴: `frame.time_delta` はフィルタ前の前のパケットとの差、`frame.time_delta_displayed` は表示されたパケット同士の差。必ず後者を使う。最初のパケットの差は 0 なので捨てる。どちらが 0 か分からなければ、逆の割り当ても試す。
- 出典: BucketCTF 2023「clocks」 https://www.github.com/satoki/ctf_writeups/blob/master/BucketCTF_2023/clocks / US Cyber Games 2024「Timing is Everything」 https://ryanq47.github.io/posts/Timing_is_everything

### [Network] IP の TTL に隠した値
- 見分け方: ICMP や UDP のパケットごとに TTL が変わる。TTL が 2 種類（64 と 65 など）しかない、あるいは 32〜126 の範囲に収まっている。
- 解法: TTL をパケットの順に取り出す。印字可能な範囲なら文字として読み、2 種類ならビットとして 8 ビットずつまとめる。TTL を並べ替えの通し番号に使っている問題もある。
- コマンドの要点: `tshark -r a.pcap -Y 'icmp.type==8' -T fields -e ip.ttl | awk '{printf "%c",$1}'` / 2 値なら `-e ip.ttl | tr -d '\n' | sed 's/64/0/g;s/65/1/g'`
- 落とし穴: 応答（echo reply）は相手の OS の既定の TTL になるので、要求側だけを使う。経路の途中で TTL が減っているときは、一定の差を足して戻す。
- 出典: PatriotCTF 2024「Simple Exfiltration」 https://shreethaar.github.io/ctf-writeups/writeups/2024/PatriotCTF/simple-exfiltration / kashiCTF 2026 https://vkkkv.github.io/wp/kashiCTF2026/kashictf2026-mid-forensics

### [Network] IP ID・予約ビット（evil bit）・その他のヘッダの値に隠したデータ
- 見分け方: ペイロードは同じかほとんど空で、`ip.id`、`ip.flags.rb`、TCP のシーケンス番号、ウィンドウ、送信元ポート、ICMP の識別子のどれかに不自然な値が並ぶ。
- 解法: 変化しているフィールドを探す。値を ASCII として読むか、下位 1 バイトを取るか、決まった数で XOR する。予約ビットが立っているパケットだけを選ぶと、そのパケットのデータが flag になる問題もある。
- コマンドの要点: `tshark -r a.pcap -Y 'tcp.flags.syn==1' -T fields -e ip.id` / `tshark -r a.pcap -Y 'ip.flags.rb==1' -T fields -e data.data` / scapy の `[p[IP].id & 0xff for p in pkts]`
- 落とし穴: 通常の OS は IP ID を 1 ずつ増やすので、連続して増える値はただのカウンタ。順番が通し番号のフィールドで決まっているときは、先に並べ替える。どのフィールドか分からなければ、フィールドごとに値の種類の数を数えて、変化が不自然なものを探す。
- 出典: SherpaCTF 2024「In My Head」 https://faridarif.github.io/posts/SherpaCTF2024-InMyHead / LA CTF 2023「EBE」 https://siunam321.github.io/ctf/LA-CTF-2023/Misc/EBE / kashiCTF 2026 https://ctftime.org/writeup/40691

---

## Forensics（21 型）

### [Forensics] PNG の IHDR の幅と高さを CRC から総当たりで戻す
- 見分け方: 画像の下の方が切れている、または開けない。`pngcheck` が IHDR の CRC エラーを出す。
- 解法: IHDR の CRC は変えずに、幅や高さだけを書き換えた問題が多い。幅と高さの候補を総当たりし、`zlib.crc32(b'IHDR'+data)` が保存されている CRC と一致する組を探す。一致した値を書き戻す。
- コマンドの要点: `pngcheck -v a.png` / `xxd a.png | head -2`（IHDR はオフセット 0x10 から幅 4 バイト、高さ 4 バイト） / Python: `for w in range(1,4000): for h in range(1,4000): if zlib.crc32(b'IHDR'+struct.pack('>II',w,h)+rest)==crc: ...`
- 落とし穴: 高さだけ増やしても、多くのビューアは CRC を気にせず表示するので、まず高さを大きくして試すのが速い。幅を間違えると、画像が斜めに崩れて見える。IDAT のデータが足りなければ、そもそも追加の行は存在しない。
- 出典: BroncoCTF「Magic Ways」 https://dev.to/exploitnotes/broncoctf-magic-ways-writeup-4ck6 / https://ctftime.org/writeup/37997 / https://ctftime.org/writeup/31233

### [Forensics] 壊されたマジックバイトやチャンク名を直す
- 見分け方: `file` が `data` と答えるが、拡張子や `strings` の結果（`IHDR`、`IDAT`、`JFIF`、`Exif`）から形式が推測できる。既存の「マジックナンバーで種類を特定」の次の一歩。
- 解法: 先頭の 8 バイト（PNG は `89 50 4E 47 0D 0A 1A 0A`、JPEG は `FF D8 FF E0`）や、チャンク名の大文字と小文字、`IEND` の CRC を正しい値に戻す。バイトの並びが 2 バイトや 4 バイト単位で逆になっている問題もある。
- コマンドの要点: `xxd a.bin | head` / `printf '\x89PNG\r\n\x1a\n' | dd of=a.png bs=1 seek=0 conv=notrunc` / 全体の反転は `python3 -c "import sys;d=open(sys.argv[1],'rb').read();open('o','wb').write(d[::-1])" a.bin`
- 落とし穴: 1 か所を直しても、別のチャンクも壊れていることが多い。直すたびに `pngcheck` で確かめる。JPEG では `FF D9` より後のデータも確認する。
- 出典: picoCTF 2021 の画像修復の問題などを含む https://ctftime.org/writeup/32967 / https://dev.to/rudycandy/pngcheck-in-ctf-how-to-analyze-and-repair-png-files-84o

### [Forensics] JPEG・WAV の steghide と、パスフレーズの総当たり（stegseek）
- 見分け方: JPEG、BMP、WAV、AU のファイルで、見た目やメタデータに異常がない。問題文に「パスワード」「隠した」とある。PNG なら zsteg を先に使う（既存の LSB のカード）。
- 解法: まずパスフレーズを空にして試す。次に、問題文、exiftool のコメント、ファイル名、別の段で見つけた文字列を試す。それでも駄目なら、stegseek で rockyou を総当たりする。
- コマンドの要点: `steghide info a.jpg -p ''` / `steghide extract -sf a.jpg -p PASS -xf out` / `stegseek a.jpg rockyou.txt` / stegseek が無ければ `while read p; do steghide extract -sf a.jpg -p "$p" -f -q && break; done < list.txt`
- 落とし穴: steghide は PNG を扱えない。stegseek はシード総当たり（`--seed`）で、パスフレーズなしに埋め込みの有無も判定できる。steghide のループは 1 秒に数十件しか試せないので、候補を絞った辞書で使う。
- 出典: SOC CTF 2024 https://breydensummers.github.io/blog/SOC-CTF-2024-Steganography-Writeup / picoCTF 2025「Hidden in plainsight」 https://nullvm.github.io/posts/picoctf-writeup-524 / BlueHens CTF 2026「red hearing」 https://ret2future.ase.ro/docs/ctfs/bluehens2026/forensics/red-hearing/

### [Forensics] 音声のスペクトログラムに文字や画像が描かれている
- 見分け方: WAV や MP3 が、聞くと雑音や機械音にしか聞こえない。高い周波数に何かがある。
- 解法: スペクトログラムを画像にして見る。Audacity や Sonic Visualiser が無くても、sox や Python で作れる。周波数の範囲、窓のサイズ、色の濃さを変えると読みやすくなる。
- コマンドの要点: `sox a.wav -n spectrogram -o spec.png -x 2000 -y 1025` / Python: `scipy.signal.spectrogram` と matplotlib の `pcolormesh`（対数スケール） / ステレオなら左右を分けて見る（`sox a.wav l.wav remix 1`）
- 落とし穴: 文字が反転していたり、片方のチャンネルにだけあったりする。モールス信号に聞こえても、実はスペクトログラムの問題ということがある（逆もある）。同じファイルの中で、前半と後半で別の方式（SSTV など）が使われていることもある。
- 出典: GCTF 2023「Frequency」 https://encient.gitbook.io/ctf-writeups-and-notes/ctf-writeup/gctf-2023/frequency / BackdoorCTF 2023「Sonic Hide and Seek」 https://ctftime.org/writeup/38368

### [Forensics] SSTV（低速度の画像の電波）の音声を画像に戻す
- 見分け方: 「ピーギャー」と高さの変わる音が数十秒〜数分続く。問題文に無線、宇宙、ISS、アマチュア無線、テレビとある。
- 解法: SSTV の復号器で画像に戻す。コマンドラインの `sstv`（colaclanth/sstv、Python）ならモードを自動で判定して PNG を出す。復号した画像に flag が書かれているか、QR コードなど次の段がある。
- コマンドの要点: `sstv -d a.wav -o out.png`（Python の sstv パッケージ） / 標本化周波数が合わなければ `sox a.wav -r 44100 -c 1 b.wav` / QSSTV や Robot36 を使う場合は、音を仮想の音声入力に流す。
- 落とし穴: 開始の VIS コードが切れていると、モードが判定できない。その場合は Robot36、Martin M1、Scottie S1 などを手で指定して試す。画像が斜めになるのは、標本化周波数のずれが原因。
- 出典: SrdnlenCTF 2023 https://ctftime.org/writeup/38091 / rgbCTF 2020 https://ctftime.org/writeup/22354

### [Forensics] DTMF（電話のプッシュ音）を数字に戻し、さらに復号する
- 見分け方: 電話をかけるときの「ピッポッパ」が続く音声。問題文に電話、ダイヤル、電話番号とある。
- 解法: multimon-ng で DTMF を数字に戻す。出てきた数字の列は、そのままでは flag にならないことが多い。8 進や 10 進の ASCII、携帯電話の文字入力（同じキーを押した回数で文字を選ぶ方式）として読み直す。
- コマンドの要点: `sox a.wav -t raw -r 22050 -e signed-integer -b 16 -c 1 - | multimon-ng -t raw -a DTMF -` / multimon-ng が無ければ、Python で短い区間ごとに FFT（または Goertzel 法）を行い、低い群（697〜941 Hz）と高い群（1209〜1633 Hz）のそれぞれで最も強い周波数を選ぶ。
- 落とし穴: 同じ数字が続くと、間の無音を見落として 1 回に数えてしまう。復号器が拾わない短い音や、DTMF 以外の音（モデムの音など）が混ざっていることがある。スペクトログラムで 2 本の線が同時に出ているかを確かめる。
- 出典: MetaCTF Flash CTF 2026「Phone Home」 https://razvanttn.gitbook.io/ctf/2026/metactf/phone-home / DownUnderCTF 2025「Down to Modulate Frequencies」 https://jedi.gitbook.io/jedi/ctf-archive/downunderctf-2025/down-to-modulate-frequencies-100-pts / Killer Queen CTF 2021 https://nissen96.github.io/CTF-writeups/writeups/2021/Killer-Queen-CTF/Underscore-in-Corrupted.html

### [Forensics] 壊れた zip の構造（ローカルヘッダ、中央ディレクトリ、EOCD）を直す
- 見分け方: `unzip` や 7z が「中央ディレクトリが無い」「オフセットが不正」「CRC エラー」と言う。`PK\x03\x04` と `PK\x01\x02`、`PK\x05\x06` の数が合わない。
- 解法: zip の情報は、ローカルヘッダと中央ディレクトリの 2 か所にある。壊れていない方の値（圧縮方式、サイズ、CRC、ファイル名の長さ）を、壊れた方に書き写す。軽い破損なら `zip -FF` で修復できる。
- コマンドの要点: `zip -FF a.zip --out fixed.zip` / `zipdetails a.zip`（無ければ `python3 -m zipfile -l a.zip`） / `grep -c` の代わりに `python3 -c "import sys;d=open(sys.argv[1],'rb').read();print([d.count(s) for s in (b'PK\x03\x04',b'PK\x01\x02',b'PK\x05\x06')])" a.zip` / 7z は多少の破損でも展開できる（`7z x a.zip`）。
- 落とし穴: 圧縮方式が「無圧縮（0）」に書き換えられ、実際は deflate（8）ということがある。暗号化のフラグ（汎用フラグの bit 0）だけが立てられた「偽の暗号化 zip」もある。この場合はビットを 0 にすれば展開できる。
- 出典: https://ctftime.org/writeup/33316 / BSides「Excavator」 https://acergion.github.io/writeups/bsides-excavator-2ce9e73a17aa80d286cbf3056a125659 / Google CTF 2022「APPNOTE」 https://kitctf.de/writeups/appnote

### [Forensics] ZipCrypto の既知平文攻撃（bkcrack）（補足）
- 見分け方: 暗号化 zip で、パスワードは辞書で見つからない。`7z l -slt` の `Method` が `ZipCrypto`（AES ではない）。中に PNG、XML、既知のファイルなど、先頭が予測できるものがある。既存カード「暗号化 zip のパスワード」の補足。
- 解法: 中のファイルの平文を 12 バイト以上（うち 8 バイト以上は連続して）用意する。PNG なら先頭の 16 バイトがほぼ決まっている。bkcrack で内部鍵を求め、パスワードなしの zip を作り直して展開する。
- コマンドの要点: `printf '\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR' > plain` / `bkcrack -C a.zip -c flag.png -p plain` / `bkcrack -C a.zip -k K0 K1 K2 -D decrypted.zip`
- 落とし穴: 対象のファイルが「Store（無圧縮）」でないと、平文の先頭がそのまま使えない（deflate なら、圧縮後のバイトを用意する必要がある）。zip のローカルヘッダの `PK\x03\x04` は暗号化された中身ではないので、平文としては使えない。
- 出典: BuckeyeCTF 2024 https://ctftime.org/writeup/39498 / TJCTF 2025 https://ctf.gg/blog/tjctf-2025/misc

### [Forensics] PDF の内部（ストリーム、隠しオブジェクト、増分更新、JavaScript）
- 見分け方: PDF の表示には flag が無い。`strings` で `/FlateDecode`、`/JavaScript`、`/EmbeddedFile`、複数の `%%EOF` が見える。
- 解法: 全オブジェクトのストリームを展開して読む。表示されていないオブジェクト、埋め込みファイル、JavaScript、白い文字や画像の下に隠れた文字、増分更新の前の版を確認する。
- コマンドの要点: `pdftotext -layout a.pdf -`（白い文字や隠れた文字も出る） / `qpdf --qdf --object-streams=disable a.pdf q.pdf`（全ストリームを展開した平文の PDF になる） / Python: `re.findall(rb'stream\r?\n(.*?)endstream', d, re.S)` を `zlib.decompress` / `binwalk` は PDF の中を見られないので使わない。
- 落とし穴: FlateDecode の後にさらに ASCII85 や ASCIIHex、base64 が重なっていることがある。複数の `%%EOF` があれば、最初の `%%EOF` までを切り出すと古い版が読める。偽の flag のオブジェクトが混ざる。
- 出典: justCTF 2020「PDF is broken」 https://blog.trailofbits.com/2021/02/02/pdf-is-broken-a-justctf-challenge/ / scriptCTF 2025 https://jia.je/ctf-writeups/2025-08-16-scriptctf2025/pdf.html / https://ctftime.org/writeup/40573

### [Forensics] Office のマクロ（olevba）と、OOXML を zip として開く
- 見分け方: `.docm`、`.xlsm`、`.doc`、`.xls` のファイル。問題文に「マクロ」「添付ファイル」「請求書」とある。
- 解法: 実行せずに VBA を取り出して読む。`AutoOpen` や `Document_Open` から追い、文字列の難読化（Chr の連結、XOR、base64）を Python で再現する。OOXML（docx、xlsx、pptx）は zip なので、展開して `word/document.xml`、`word/media/`、`vbaProject.bin`、隠しシート、コメントを見る。
- コマンドの要点: `olevba --deobf a.docm`（oletools、Python） / `7z x a.docx -oout && grep -ro 'flag' out` / `strings -el vbaProject.bin` / 隠しシートは `xl/workbook.xml` の `state="hidden"`
- 落とし穴: マクロを Office で実行しない（本物のマルウェアの可能性がある）。olevba の出力の中で、PowerShell に渡す文字列が UTF-16 の null 文字入りで読みにくいことがある。flag は MsgBox に出すだけの値や、変数を 1 つ変えると出る値として入っていることが多い。
- 出典: UofTCTF 2024「EnableMe」 https://ctftime.org/writeup/38472 / HTB HackTheBoo 2022「Halloween Invitation」 https://cristi075.github.io/HTB-HackTheBoo-2022-Forensics3-Halloween-Invitation / BrunnerCTF 2025 https://ctftime.org/writeup/40384

### [Forensics] Windows のメモリダンプ: Volatility 3 の基本のプラグイン
- 見分け方: `.raw`、`.mem`、`.vmem`、`.dmp` の数 GB のファイル。
- 解法: `windows.info` で OS を確認し、`windows.pslist` と `windows.pstree` で怪しいプロセスを探す。`windows.cmdline` でコマンドラインを読み、`windows.filescan` でファイル名を grep し、`windows.dumpfiles` で取り出す。ネットワークは `windows.netscan`、ハッシュは `windows.hashdump`。
- コマンドの要点: `vol -f m.raw windows.cmdline` / `vol -f m.raw windows.filescan | grep -i flag` / `vol -f m.raw windows.dumpfiles --virtaddr 0x...` / 環境に無いので、必要なら sandbox に Volatility 3（Python）を入れてもらう。
- 落とし穴: Volatility 3 は初回にシンボル表をダウンロードするので、ネットワークのない環境では失敗する。cmd.exe の履歴は `windows.cmdline` ではなく、conhost のメモリに残る。Volatility 2 の profile の指定は 3 では不要。
- 出典: WolvCTF 2024 https://infosecwriteups.com/wolvctf-2024-forensics-challenges-3f307fab6576 / Intigriti CTF 2024「Hoarded flag」 https://ctftime.org/writeup/39675 / ImaginaryCTF 2024「Crash」 https://medium.com/@zeroair41/solving-the-crash-forensics-challenge-on-imaginary-ctf-2024-3af6f12172ab

### [Forensics] Volatility なしでメモリダンプを読む（strings、grep、Python）
- 見分け方: メモリダンプの問題で、Volatility が使えない、またはシンボル表が無い（Linux の LiME のダンプなど）。初級ではこれだけで解けることが多い。
- 解法: ASCII と UTF-16LE の両方で strings を取り、flag の接頭辞、`Linux version`、コマンドの履歴（`.bash_history` の断片、`cmd.exe` や `powershell` の文字列）、URL を grep する。ファイルの断片は binwalk や foremost で切り出す。
- コマンドの要点: `strings -a m.raw | grep -E 'flag\{|CTF\{'` / `strings -a -el m.raw | grep -i flag`（UTF-16） / `strings -a m.raw | grep -i 'linux version' | sort -u` / `binwalk -e m.raw`（ただし時間がかかる） / Python: `re.finditer(rb'f\x00l\x00a\x00g\x00', d)`
- 落とし穴: ASCII だけの grep では、偽の flag しか見つからないことがある（Windows の多くの文字列は UTF-16）。メモリはページ単位で断片化しているので、長いファイルは途中で切れる。base64 などで変換された flag は、接頭辞の grep では見つからない。
- 出典: SharkyCTF 2020「EZDump」 https://synacktiv.com/publications/sharkyctf-ezdump-writeups-linux-forensics-introduction / https://ctftime.org/writeup/37277

### [Forensics] Windows のイベントログ（evtx）を Python で読む
- 見分け方: `.evtx` のファイル（Security.evtx、System.evtx、Microsoft-Windows-PowerShell%4Operational.evtx、Sysmon など）。
- 解法: XML に変換して、イベント ID で絞る。4624 と 4625（ログオンの成功と失敗）、4688（プロセスの作成とコマンドライン）、4720（アカウントの作成）、7045（サービスの登録）、4104（PowerShell のスクリプトブロック）、Sysmon の 1（プロセスの作成）がよく問われる。
- コマンドの要点: `python3 -m Evtx.Views Security.evtx > sec.xml`（python-evtx、`evtx_dump.py` でも同じ） / `grep -A30 '<EventID>4688' sec.xml | grep -E 'NewProcessName|CommandLine'` / chainsaw があれば `chainsaw search -t 'Event.System.EventID: =4104' logs/`
- 落とし穴: 4688 のコマンドラインは、監査の設定で有効にしていないと空になる。4104 は長いスクリプトを複数のイベントに分割するので、ScriptBlockId ごとに MessageNumber 順に連結する。時刻は UTC で記録されている。
- 出典: CrateCTF 2025「Evenemang」 https://blog.osiris.cyber.nyu.edu/cratectf-2025-writeup-evenemang / picoCTF 2025「Event-Viewing」 https://mqcybersec-website.pages.dev/writeups/picoctf-eventviewing / HTB Sherlock「Logjammer」（2024） https://0xdf.gitlab.io/2024/05/16/htb-sherlock-logjammer.html

### [Forensics] Windows のレジストリのハイブ（NTUSER.DAT、SOFTWARE、SYSTEM）
- 見分け方: `NTUSER.DAT`、`SAM`、`SYSTEM`、`SOFTWARE` のファイル、またはディスクイメージの中の `Windows\System32\config`。
- 解法: よく問われるキーを順に見る。自動起動は `Software\Microsoft\Windows\CurrentVersion\Run`。最近開いたファイルは `RecentDocs`。検索語は `WordWheelQuery`。入力した URL は `TypedURLs`。実行したプログラムは `UserAssist`（ROT13 で記録）。コンピュータ名は `SYSTEM\ControlSet001\Control\ComputerName`。
- コマンドの要点: Python の `regipy`（`registry-dump NTUSER.DAT`）や `python-registry` でキーを列挙する / `strings -el NTUSER.DAT | grep -i flag` でも当たることが多い / RegRipper があれば `rip.pl -r NTUSER.DAT -p run`
- 落とし穴: `.LOG1` と `.LOG2` が付いている「汚れた」ハイブは、ログを適用しないと最新の値が見えない。UserAssist の名前は ROT13、RecentDocs の値は UTF-16 のバイナリ。値の名前そのものが符号化されていることもある。
- 出典: Huntress CTF 2024「Zimmer Down」 https://itsmonish.pages.dev/blog/huntress-ctf-2024/forensics-zimmer-down / ImaginaryCTF 2025「Obfuscated 1」 https://dhtson.github.io/blogs/ImaginaryCTF-2025-Foren-Obfuscated-1 / https://ctftime.org/writeup/26118

### [Forensics] ブラウザの履歴（SQLite）を読む
- 見分け方: `places.sqlite`（Firefox）、`History`（Chrome、Edge）、`cookies.sqlite`、`formhistory.sqlite`、`Login Data` のファイル、またはユーザーのプロファイルのフォルダ。
- 解法: sqlite3 で表を開き、URL、ページの題名、検索語を時刻順に並べる。Firefox は `moz_places` と `moz_historyvisits`、Chrome は `urls`、`visits`、`keyword_search_terms`、`downloads`。
- コマンドの要点: `sqlite3 places.sqlite "select datetime(v.visit_date/1000000,'unixepoch'),p.url,p.title from moz_historyvisits v join moz_places p on p.id=v.place_id order by 1"` / Chrome: `select datetime(last_visit_time/1000000-11644473600,'unixepoch'),url,title from urls order by 1` / 先に `strings History | grep -i flag`
- 落とし穴: 時刻の基準が違う（Firefox は 1970 年から、Chrome は 1601 年からのマイクロ秒）。`-wal` のファイルが残っていれば、同じフォルダに置いてから開く（未反映の履歴が入っている）。読み取り専用のコピーで作業する。URL の中の flag が ROT13 や base64 になっていることがある。
- 出典: GCTF 2023「History」 https://encient.gitbook.io/ctf-writeups-and-notes/ctf-writeup/gctf-2023/history / MetaCTF Flash CTF「Browser, Wowser」 https://metactf.com/?p=2552 / https://ctftime.org/writeup/39676

### [Forensics] Firefox に保存されたパスワード（logins.json と key4.db）を復号する
- 見分け方: Firefox のプロファイルのフォルダに `logins.json` と `key4.db` がある。問題文で「保存されたパスワード」を問われる。
- 解法: `key4.db` の主鍵で `logins.json` の暗号化されたユーザー名とパスワードを復号する。主パスワードが設定されていなければそのまま復号でき、設定されていれば辞書で総当たりする。
- コマンドの要点: `python3 firefox_decrypt.py profile_dir/`（NSS が必要） / NSS が無ければ、Python だけで key4.db を読む実装（`firepwd.py`、pycryptodome と pyasn1 を使う）
- 落とし穴: Firefox の版によって形式が違う（古い版は `key3.db` と `signons.sqlite`）。Chrome の `Login Data` は Windows の DPAPI で暗号化されているので、ユーザーのパスワードかマスターキーが別に必要。
- 出典: https://ctftime.org/writeup/27632

### [Forensics] git の履歴から消された flag を復元する
- 見分け方: 配布物に `.git` のフォルダがある。`git log` には flag を消したというコミットがある。またはブランチが無く、`git log` が空。
- 解法: 過去のコミットの差分、他のブランチ、タグ、stash、reflog を順に見る。どこにも参照されていないオブジェクトは `git fsck` で探し、`git cat-file -p` で中身を読む。
- コマンドの要点: `git log -p --all` / `git log --all --oneline -S flag` / `git stash list` / `git reflog` / `git fsck --lost-found --no-reflogs` → `git cat-file -p HASH` / パックの中の全オブジェクトは `git verify-pack -v .git/objects/pack/*.idx`
- 落とし穴: 配布物の `.git` は信頼できないので、sandbox の中で開く（`core.fsmonitor` や hooks の設定で、git コマンドを打っただけで任意のコマンドが実行されることがある）。flag が複数のオブジェクト（コミット、タグ、blob）に分けて置かれている問題もある。`.git/objects` は zlib で圧縮されているので、`git` が無くても Python の `zlib.decompress` で読める。
- 出典: picoCTF（ディスクと git のオブジェクトの復元） https://infosecwriteups.com/digging-up-the-dead-disk-forensics-git-object-archaeology-picoctf-walkthrough-465fcfdefd07 / squ1rrel CTF 2026「gitting the secret」 https://ret2future.ase.ro/docs/ctfs/squ1rrel2026/misc/gitting-the-secret/ / https://ctftime.org/writeup/27429

### [Forensics] 壊れた QR コードを直して読む
- 見分け方: QR コードの画像の一部が塗りつぶされている、切り取られている、位置検出のマーク（3 隅の四角）が欠けている、色が反転している。
- 解法: 位置検出のマーク、タイミングパターン、位置合わせのマークは形が決まっているので描き直す。15 ビットの形式情報（誤り訂正のレベルとマスク）は 2 か所にあるので、残っている方から読む。誤り訂正の範囲内の欠けなら、そのまま読める。それでも読めなければ QRazyBox で 1 マスずつ入力し、Reed-Solomon で訂正する。
- コマンドの要点: `zbarimg a.png`（Python なら `pyzbar` か OpenCV の `cv2.QRCodeDetector`） / 色の反転は `convert a.png -negate b.png`、Python の Pillow なら `ImageOps.invert` / 余白（quiet zone）を足すと読めることがある。
- 落とし穴: 余白がないと、復号器が QR コードを見つけられない。マスクのパターンを 8 通り試すと読めることがある。読めた内容がさらに base64 などになっていることもある。
- 出典: NewYearCTF 2025「broken qrcode」 https://emree-1.github.io/posts/newyearctf2025-broken-qrcode / HSCTF 2020「N95」 https://deut-erium.github.io/WriteUps/2020/HSCTF/miscellaneous/N-95/2020-06-06-HSCTF-2020-Misc-N95 / STACK the Flags 2020 https://readmedium.com/how-to-decode-a-partially-visible-or-damaged-qr-code-a-ctf-writeup-for-stack-the-flags-2020-4ef0eb6a018f

### [Forensics] ディスクイメージの削除ファイルと ADS を sleuthkit や Python で取り出す（補足）
- 見分け方: `.dd`、`.img`、`.E01`、`.vhd` のイメージで、マウントしても目的のファイルが無い。既存カード「ディスクイメージ・ISO をマウント / 展開して中を見る」と、防衛省 CTF の NTFS のカードの補足。
- 解法: パーティションの開始セクタを調べ、`fls -r -d` で削除されたファイルを、`fls -r` の `:` 付きの名前で ADS を一覧にする。inode 番号を指定して `icat` で中身を取り出す。sleuthkit が無ければ、Python の `pytsk3` か `dissect.ntfs` で同じことができる。
- コマンドの要点: `mmls d.img` / `fls -o 2048 -r d.img | grep -E '\*|:'`（`*` が削除、`:` が ADS） / `icat -o 2048 d.img 64-128-2 > out` / 7z も NTFS の ADS を `file:stream` の名前で展開できる（`7z x d.img`）。
- 落とし穴: `icat` の ADS の指定は `inode-type-id` の形（`fls` の出力をそのまま使う）。削除ファイルのクラスタが再利用されていると、中身は別のデータになっている。FAT の削除ファイルは、ファイル名の先頭 1 文字が消えている（`_` などに置き換わる）。
- 出典: Space Heroes CTF 2023「Space Stream」 https://ctftime.org/writeup/36866 / H7CTF 2025「RecoverFS」 https://ctftime.org/writeup/40457 / picoCTF 2023「Operation Orchid」 https://tan-junwei.github.io/CTF-Writeups/PicoCTF/Forensics/Operation-Orchid

### [Forensics] RDP のビットマップキャッシュから画面のかけらを組み立てる
- 見分け方: `Cache0000.bin` や `bcache22.bmc` のファイル（`AppData\Local\Microsoft\Terminal Server Client\Cache`）。問題文で、リモートデスクトップで見ていた画面を問われる。
- 解法: bmc-tools（Python）でキャッシュを 64×64 の小さな bmp に分け、まとめた画像（collage）も作る。小さな画像を並べ替えて、文字が読める部分を探す。
- コマンドの要点: `python3 bmc-tools.py -s Cache0000.bin -d out/ -b`（`-b` で collage も出力） / 大きい collage から見る。
- 落とし穴: タイルの順序は画面の順序と一致しないので、文字が分断されている。手で並べるか、隣り合うタイルの端の色を比べて並べる。
- 出典: WaniCTF 2024「Surveillance_of_sus」 https://zenn.dev/cyber_tornato/articles/2a4a172951a147

### [Forensics] ストリーミング動画（RTP の H.264）を pcap から取り出す（補足）
- 見分け方: pcap の大半が RTP で、ペイロードの型が動的（96 など）。音声ではなく動画。既存カード「RTP / 音声・動画ストリームを再生する」の補足。
- 解法: UDP を RTP として解釈させ、H.264 のペイロードを取り出して `.264` にする。ffmpeg で mp4 に変換して再生する。
- コマンドの要点: `tshark -r a.pcap -d udp.port==5004,rtp -o rtp.heuristic_rtp:TRUE -Y rtp -T fields -e rtp.payload` / videosnarf や Wireshark の H.264 抽出プラグインで `.264` を作る / `ffmpeg -i out.264 -c copy out.mp4`
- 落とし穴: FU-A で分割された NAL を、開始コード（`00 00 00 01`）を付けて組み直す必要がある。単純にペイロードを連結しただけでは再生できない。SPS と PPS が SDP（RTSP の DESCRIBE の応答）の中にあり、RTP 側には流れていないことがある。
- 出典: WaniCTF 2024「I_wanna_be_a_streamer」 https://qiita.com/claustra01/items/d13be7d09e7a7b8e3347 / https://majestic9169.github.io/ctfs/wanictf-2024/forensics/i_wanna_be_a_streamer

---

## 件数
- Network: 21 型（補足 3: TFTP、TLS の鍵ログ、DNS の並べ方）
- Forensics: 21 型（補足 4: ZipCrypto の既知平文、ディスクイメージの削除ファイルと ADS、RTP の動画、および既存 LSB カードへの zsteg の言及は stegseek のカードに含めた）
- 合計: 42 型
