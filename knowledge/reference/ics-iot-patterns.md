# OT/ICS・IoT の解法の型（2015〜2026 の writeup から）

前提: tshark と Python（scapy、numpy、pymodbus、python-snap7 など）を Linux コンテナで使う。URH・GNU Radio・Saleae Logic・PulseView は無いものとして代わりの手段を書く。
既存カードと重なるもの（Modbus の値に ASCII、MQTT の PUBLISH、BLE の ATT、RFC ネタとしての CoAP）は書かず、必要なものは「補足」として差分だけを書いた。

共通の最初の一手（全カード共通）:
- `tshark -r x.pcap -qz io,phs` でプロトコルの内訳を見る。ICS のプロトコルは標準ポート以外だと `data` としか出ないので、`-d tcp.port==PORT,PROTO` で Decode As する。
- 標準ポート: Modbus 502/tcp、S7comm 102/tcp、DNP3 20000/tcp、IEC 104 2404/tcp、BACnet 47808/udp、EtherNet/IP 44818/tcp・2222/udp、OPC UA 4840/tcp、MQTT 1883/tcp、CoAP 5683/udp。

---

### [Network] 稼働中の Modbus/TCP サーバに pymodbus で読み書きする（unit ID の走査、coil を書いて状態を変える）
- 見分け方: nc 先が 502/tcp か「PLC」「SCADA」「ポンプ」「扉」と書かれ、配布物に HMI の画面や ST（構造化テキスト）がある。pcap ではなく生きた機器を相手にする。
- 解法: unit ID（slave ID）を 0〜247 で走査し、応答する ID ごとに coil（FC1）、discrete input（FC2）、holding register（FC3）、input register（FC4）を読む。値を ASCII にしてみる。制御が条件なら、配布された ST やラダーの条件どおりに coil（FC5/15）や register（FC6/16）を書き、状態の変化で flag が出る（HMI や別の register に現れる）。
- コマンドの要点:
  - `from pymodbus.client import ModbusTcpClient; c=ModbusTcpClient(host,port=502); c.connect()`
  - `r=c.read_holding_registers(0, count=100, slave=uid)` → `b''.join(v.to_bytes(2,'big') for v in r.registers)`
  - `c.write_coil(addr, True, slave=uid)`、`c.write_registers(addr, [..], slave=uid)`
  - 応答の例外は `r.isError()`。例外コード 2（不正なアドレス）が返る範囲の境目で、使われているアドレスの範囲が分かる。
- 落とし穴: pymodbus のバージョンでキーワードが `unit=` → `slave=` → `device_id=`（3.10 以降）と変わる。アドレスは 0 始まり（仕様書の 40001 は holding register の 0 番）。1 回の読み出しは register 125 個まで。書いた直後は PLC のスキャン周期を待ってから読み直す。
- 出典: HTB Business CTF 2023「Scada Breach」 https://godylockz.github.io/posts/scada-breach / TJCTF ほか多数の Modbus 問題の手順は https://ctftime.org/writeup/31455 / LeHack 2025 https://justintype.github.io/writeups/lehack2025-modbus

### [Network] Modbus の独自の function code（0x64 など）で機器のメモリを読む
- 見分け方: 標準の FC1〜4 で読める値が空か意味がなく、説明文やドキュメントに「独自コマンド」「メモリブロック」とある。pcap 内に 0x41〜0x48、0x64〜0x6E（ユーザ定義の範囲）の function code がある。
- 解法: MBAP ヘッダ（transaction ID 2 バイト、protocol ID 0、length 2 バイト、unit ID 1 バイト）＋ function code ＋独自のペイロードを自分で組み、生ソケットで送る。pcap に正規の要求があれば、そのバイト列をそのまま、またはアドレスと長さだけ変えて送る。アドレスを進めながら全メモリを吸い出す。
- コマンドの要点:
  - `pdu=bytes([0x64,0x20])+struct.pack('>HB',addr,16)`; `mbap=struct.pack('>HHHB',tid,0,len(pdu)+1,uid)`; `s.send(mbap+pdu)`
  - 応答の function code が `0x80|fc` なら例外。
  - pcap 側: `tshark -r x.pcap -Y 'modbus.func_code >= 65' -T fields -e modbus.func_code -e tcp.payload`
- 落とし穴: pymodbus でやるなら独自の Request/Response クラスを decoder に登録する必要があり、生ソケットの方が速い。length フィールドは unit ID から数える。
- 出典: HTB Business CTF 2024「Sneak Peak」 https://d3vn0mi-portfolio.pages.dev/blog/writeups/ctf/2024_vault_of_hope/ics_sneak_peak

### [Network] Modbus RTU（シリアル）のフレームを読む・CRC16 を計算して偽の要求を作る
- 見分け方: 16 進の行が `01 03 00 00 00 0A C5 CD` のように「unit ID、function code、…、末尾 2 バイト」の形。MBAP ヘッダが無い。シリアル（RS-485）のログやロジアナの UART 復号結果として渡される。
- 解法: 先頭 1 バイトが slave ID、次が function code、最後の 2 バイトが CRC16/MODBUS（リトルエンディアン）。要求と応答を対にしてレジスタ値を取り出す。「slave ID や値を書き換えて送れ」型は、書き換えた後に CRC を計算し直して付ける。
- コマンドの要点:
  - CRC: `crc=0xFFFF; for b in d: crc^=b; for _ in range(8): crc=(crc>>1)^0xA001 if crc&1 else crc>>1` → `d+crc.to_bytes(2,'little')`
  - TCP に包まれた RTU（RTU over TCP）は tshark で `-d tcp.port==PORT,mbrtu`
- 落とし穴: CRC のバイト順を逆にしがち（下位バイトが先）。Modbus ASCII 形式（`:` で始まり LRC、CRLF で終わる）と混同しない。
- 出典: SquareCTF 2020 系の RTU 問題 https://ctftime.org/writeup/24539 / 同じ大会の coil 書き込み https://ctftime.org/writeup/24547

### [Network] S7comm の pcap（Read/Write Var、PLC の停止、時刻の設定）
- 見分け方: 102/tcp、TPKT＋COTP の上に S7comm。題に「Siemens」「S7」「PLC が止まった」。
- 解法: ROSCTR（1=Job、3=Ack_Data、7=Userdata）と parameter の function で分類する。Write Var（0x05）の data 部が攻撃者の書いた値、Read Var（0x04）の応答が読まれた値。PLC Stop（0x29）や PI Service（0x28）が「いつ止められたか」の答えになる。Userdata の時刻設定や SZL 読み出しに機器の型番・シリアル・日時が入る。Wireshark の公式サンプル pcap と差分を取ると、改変された 1 パケットだけが浮く。
- コマンドの要点:
  - `tshark -r x.pcap -Y 's7comm.param.func == 0x05' -T fields -e frame.number -e s7comm.param.item.db -e s7comm.param.item.address -e s7comm.resp.data`
  - `-Y 's7comm.param.func == 0x29'`（停止）、`-Y 's7comm.header.rosctr == 7'`（Userdata）
  - scapy では TPKT/COTP の層が無いので `bytes(pkt[TCP].payload)[7:]` から S7 ヘッダ（0x32 で始まる）を読む。
- 落とし穴: S7comm-plus（S7-1200/1500、先頭 0x72）は別のディセクタ（Wireshark 標準には無い）で、中身は読めないことが多い。標準外ポートは `-d tcp.port==PORT,tpkt`。
- 出典: MAPNA CTF 2024 の S7comm 問題 https://ctftime.org/writeup/38540 / BruCON 2023 CTI https://cryptax.github.io/brucon2023-cti

### [Network] 稼働中の S7 PLC に python-snap7 でつなぐ（CPU 情報、DB の総当たり、停止）
- 見分け方: 102/tcp（または変えたポート）が開いていて、問いが「型番は」「止めよ」「隠された値」。
- 解法: `get_cpu_info()` で型番・シリアル・モジュール名、`plc_stop()` で停止、`db_read(db, start, size)` で DB を読む。DB 番号は不明なので 1 から順に試し、例外にならない番号を記録する。読めたバイト列を ASCII で見る。
- コマンドの要点:
  - `import snap7; c=snap7.client.Client(); c.connect(ip, rack, slot, tcp_port=PORT)`
  - `for db in range(1,10000): try: d=c.db_read(db,0,64) ...`
  - M（マーカ）、I、Q 領域は `c.read_area(snap7.type.Areas.MK, 0, 0, 64)`（版によって `snap7.types`）
- 落とし穴: connect にホスト名を渡すと失敗するので IP に解決してから渡す。rack/slot は (0,1)、(0,2)、(0,0) を順に試す。pip の名前は python-snap7、import は snap7。停止は応答が無いので、状態読み出しや pcap で確かめる。
- 出典: ECW 2025「Who am I / Stop this PLC / Hidden value」 https://wepfen.github.io/writeups/ecw-2025-indus / BruCON 2023 https://cryptax.github.io/brucon2023-cti

### [Network] DNP3 の pcap（function code、object の group と variation、時刻の書き込み）
- 見分け方: 20000/tcp、先頭 0x05 0x64 のリンク層。電力系の題（変電所、RTU、outstation）。
- 解法: アプリケーション層の function code（1=Read、2=Write、3/4=Select/Operate、5=Direct Operate、13=Cold Restart、129=Response）で絞る。値は object（Group 30=Analog Input、Group 1=Binary Input、Group 12=CROB、Group 50=時刻）に入る。「最後の時刻設定」「最小の負のアナログ値」「誰が Operate したか」を答える型が多い。
- コマンドの要点:
  - `tshark -r x.pcap -Y 'dnp3.al.func == 2' -T fields -e frame.time -e dnp3.al.obj -e dnp3.al.timestamp`
  - `-Y 'dnp3.al.func in {3 4 5}'`（制御）、`-Y 'dnp3.al.obj == 7681'`（Group 30 Var 1 は 0x1E01 = 7681）
  - アナログ値は `dnp3.al.ana.int` / `dnp3.al.ana.flt`
- 落とし穴: DNP3 はリンク層で 16 バイトごとに CRC が挟まるので、scapy で生バイトを読むと値が分断される。tshark の再組み立て後のフィールドを使う。
- 出典: OT 演習資料 Sam Bowne「OT 111: DNP3」 https://www.samsclass.info/OT/proj/OT111.htm / DEF CON ICS Village CTF の出題範囲 https://www.domaintools.com/blog/def-con-ics-ctf

### [Network] IEC 60870-5-104 の pcap と、認証パケットの再送（リプレイ）
- 見分け方: 2404/tcp、先頭 0x68 の APCI。I/S/U フォーマット（STARTDT、TESTFR）。題に変電所・遮断器・給電。
- 解法: ASDU の Type ID（1=M_SP_NA 単一点、13=測定値の浮動小数、45=C_SC_NA 単一コマンド、46=二重コマンド、100=一括の問い合わせ、103=時刻同期）と IOA（情報オブジェクトのアドレス）で表を作る。稼働中の RTU が相手なら、pcap の正規のセッション（STARTDT → 認証や選択 → 実行）をそのままの順で送り直す。送信シーケンス番号 N(S)/N(R) は自分で数え直す。
- コマンドの要点:
  - `tshark -r x.pcap -d tcp.port==PORT,iec60870_104 -Y iec60870_asdu -T fields -e iec60870_asdu.typeid -e iec60870_asdu.ioa -e iec60870_asdu.causetx`
  - 再送: pcap のクライアント側ペイロードを `tcp.srcport` で抜き、`socket` で順に送って応答を待つ。
- 落とし穴: I フォーマットの N(S)/N(R) が合わないと切断される。標準外ポートは Decode As が必須（しないと data のまま）。
- 出典: HTB Cyber Apocalypse 2026「Crownspire Transfer」 https://feyrer.de/CTF/HTB-CyberApocalypseCTF2026-SaltCrown/ICS-CrownspireTransfer/writeup-ICS-CrownspireTransfer.html

### [Network] BACnet/IP の pcap（object の present-value の外れ値と object-name）
- 見分け方: 47808/udp（0xBAC0）、BVLC＋NPDU＋APDU。ビル管理（空調、センサ、照明）の題。
- 解法: object type（0=analog-input、1=analog-output、3=binary-input …）と property（85=present-value、77=object-name）で絞り、instance ごとに値を並べて外れ値を探す。外れたセンサの object-name を ReadProperty の応答から取る。Write-Property（service 15）を探せば「誰が設定値を変えたか」が分かる。
- コマンドの要点:
  - `tshark -r x.pcap -Y 'bacapp.objectType == 0 && bacapp.property_identifier == 85' -T fields -e bacapp.instance_number -e bacapp.present_value.real`
  - `-Y 'bacapp.confirmed_service == 15'`（WriteProperty）
  - 列が空なら `-T pdml` で実際のフィールド名を確かめる（版で名前が違う）。
- 落とし穴: instance 番号と object-name の対応は別のパケットにある。値は REAL（float）なので文字列ソートしない。
- 出典: CSAW Quals 2021「A Pain in the BACnet」 https://ctftime.org/writeup/30173 / scapy での自動化 https://ctftime.org/writeup/30199

### [Network] EtherNet/IP・CIP（Allen-Bradley のタグ名と値の読み書き）
- 見分け方: 44818/tcp（明示メッセージ）、2222/udp（I/O）。ListIdentity の応答にベンダ名・型番（1756 ControlLogix など）。
- 解法: pcap では CIP の Read Tag（0x4C）/ Write Tag（0x4D）のリクエストパスに ASCII のタグ名が入るので、タグ名と値を対にする。ListIdentity（command 0x63）で機器名・シリアルを答える。稼働中の機器なら pycomm3 でタグ一覧を取り、値を読む・書く。
- コマンドの要点:
  - `tshark -r x.pcap -Y 'enip.command == 0x0063'`（ListIdentity）、`-Y 'cip.service == 0x4d' -T fields -e cip.symbol -e cip.data`
  - `from pycomm3 import LogixDriver; with LogixDriver(ip) as p: p.get_tag_list(); p.read('Tag'); p.write('Tag', 1)`
- 落とし穴: Multiple Service Packet（0x0A）にまとめられた要求は 1 パケットに複数のタグが入る。UDP の I/O データはタグ名が無く、バイトの位置だけで意味が決まる。
- 出典: University of Bristol × PETRAS の OT 演習 https://birb007.github.io/blog/2023/09/hacking-bristol / TryHackMe「Industrial Intrusion」（44818 の扱い） https://hushkat.github.io/posts/industrial-intrusion

### [Network] OPC UA のサーバを匿名で Browse してノードの値を読む
- 見分け方: 4840/tcp、URL が `opc.tcp://`。HEL/ACK/OPN/MSG のメッセージ種別。
- 解法: セキュリティモード None・匿名ログインでつなぎ、Objects フォルダから再帰的に Browse し、全変数ノードの DisplayName と Value を出す。flag は独自の名前空間（ns=2 以降）のノードに入っていることが多い。pcap で暗号化なし（SecurityPolicy None）なら Read/Write の値はそのまま読める。
- コマンドの要点:
  - `from asyncua.sync import Client; c=Client('opc.tcp://ip:4840'); c.connect(); root=c.nodes.objects` → `get_children()` を再帰し `read_display_name()`、`read_value()`
  - `tshark -r x.pcap -Y opcua -T fields -e opcua.servicenodeid.numeric -e opcua.String`
- 落とし穴: エンドポイントが証明書を求める場合は `get_endpoints` で None のエンドポイントがあるか先に見る。メソッドノード（Call）に引数を渡すと値が出る型もある。
- 出典: 公開 writeup は確認できず（一般知識と asyncua の仕様による）。DEF CON ICS Village の出題範囲として名前が挙がる https://www.domaintools.com/blog/def-con-ics-ctf

### [Network] 稼働中の MQTT ブローカーで `#` と `$SYS/#` を購読し、retain されたメッセージを拾う（既存「MQTT の PUBLISH のトピックと本文」への補足）
- 見分け方: 1883/tcp が匿名で接続できる。pcap ではなく生きたブローカー。
- 解法: `#` と `$SYS/#` を購読すると、retain されたメッセージは購読直後に 1 件ずつ届く。そこで見つけた隠しトピック（管理用、カメラ、コマンド応答）を購読し直す。コマンドを受け付けるトピックがあれば、届いた形式（Base64 の JSON など）をまねて PUBLISH し、応答トピックを読む。
- コマンドの要点:
  - `mosquitto_sub -h H -t '#' -t '$SYS/#' -v -F '%t %r %p'`（`%r` で retain フラグ）
  - paho: `c.subscribe([('#',0),('$SYS/#',0)])`、`on_message` で `m.retain` を見る。
  - pcap: `tshark -Y 'mqtt.retain == 1' -T fields -e mqtt.topic -e mqtt.msg`
- 落とし穴: `#` は `$SYS` を含まない。retain は 1 トピックにつき最後の 1 件だけ。本文が画像や Base64 のことがあるのでファイルに書き出す。CONNECT の username/password が pcap にあればそれで入る。
- 出典: TryHackMe「Bugged」 https://ctftime.org/writeup/12537 （同ルームの別 writeup https://0x4b1t.github.io/writeups/bugged）

### [Network] CoAP の資源を `.well-known/core` から辿り、observe とブロック転送で全体を取る（既存「RFC ネタ・古いプロトコル」への補足）
- 見分け方: 5683/udp、電球・センサ・スマート家電の題。HTTP 風の 2.05 Content などの応答コード。2026-02 の防衛省大会で IoT の電球として出題。
- 解法: まず `GET /.well-known/core` で資源一覧（`</light>;rt=...;obs` の形、`obs` は observe 可能）を得る。各資源に GET、PUT/POST（電球の on/off など）を試す。応答が途中で切れる（Block2 オプションの M ビットが 1）なら次の番号を順に要求して連結する。observe 可能な資源は Observe=0 で登録し、通知を一定時間集めると値が順に流れてくる。
- コマンドの要点:
  - `aiocoap-client coap://H/.well-known/core`、`aiocoap-client -m PUT coap://H/light --payload on`
  - aiocoap は Block2 を自動で連結する。生で組むなら `Message(code=GET, uri=..., observe=0)` と `request.observation` の非同期反復。
  - pcap: `tshark -Y coap -T fields -e coap.code -e coap.opt.uri_path -e coap.opt.block_number -e coap.opt.observe -e coap.payload`
- 落とし穴: libcoap の `coap-client` が無い環境が多いので Python（aiocoap）を先に用意する。CON（確認型）の再送で同じ応答が重複する（Message ID で重複を除く）。資源一覧に出ない隠し資源もあるので、よくある名前（flag、admin、secret、config）は直接 GET する。
- 出典: CoAP の資源探索を「CoAP 版の dirbuster」として扱う道具の解説 https://npranav7619.github.io/CTF_Writeups/cotopaxi-guide / 大学の IoT CTF 教材（CoAP の資源値を次段の鍵にする） https://blogs.uni-bremen.de/teachingiot/files/teach-iot25-final8.pdf / RFC 7641（observe） https://datatracker.ietf.org/doc/rfc7641/

### [Network] CAN バスのログ（candump）を ID ごとに分け、珍しい ID と ISO-TP の連結を見る
- 見分け方: `(1600000000.123456) can0 123#DEADBEEF` や `can0 123 [8] DE AD ...` の行、または SocketCAN の pcap（Linux cooked＋CAN）。題に車・ECU・ドア・UDS。
- 解法: ID ごとの出現回数と、ID ごとのデータの変化を見る。数回しか出ない ID、または 1 ID だけ極端にデータ量が多い ID に flag や画像（PNG の頭）が入る。データ先頭のニブルが 0/1/2/3 なら ISO-TP（単一、最初、連続、フロー制御）なので、最初のフレームの長さに従って連続フレームを番号順につなぐ。0x7DF/0x7E0〜0x7EF の UDS では 0x27（SecurityAccess の seed/key）、0x34〜0x36（ダウンロード＝ファームウェア）、0x22（DID 読み出し）を探す。
- コマンドの要点:
  - `re.match(r'\(([\d.]+)\)\s+\S+\s+([0-9A-F]+)#([0-9A-F]*)', line)` → `collections.defaultdict(list)` に ID ごとに追加
  - 出現回数: `cut -d' ' -f3 log | cut -d'#' -f1 | sort | uniq -c | sort -n`
  - pcap: `tshark -Y 'can.id == 0x7e0' -T fields -e frame.time_relative -e can.id -e data.data`。ISO-TP は `-d can.id==0x7e0,iso15765`（版により設定名が違う）
- 落とし穴: ペイロードが 1 ビットずつや 1 バイトずつ送られる型は、ID の中のどのバイトが変わっているかを先に見る。時刻順と並び順が違う場合は時刻で並べ直す。拡張 ID（29 ビット）を 11 ビットと取り違えない。
- 出典: ALLES! CTF 2020「Socketcand[y]」 https://ctftime.org/writeup/23315 / setodaNote CTF 2021「yes you can」 https://mikecat.github.io/ctf-writeups/2021/20210821_setodaNote_CTF/Network/yes_you_can / VCC 2025（UDS でファームウェアを組み立て、seed から key） https://dparnishchev.github.io/posts/vcc_2025_password_change_policy

### [Forensics] ロジックアナライザのキャプチャ（.sal / .logicdata / .sr / CSV）の UART を Python で復号する
- 見分け方: 配布物が `.sal`（Saleae Logic 2、中身は zip）、`.logicdata`（Logic 1）、`.sr`（sigrok、zip）、または「時刻,ch0,ch1」の CSV。題に serial、debug、boot log。
- 解法: zip を展開して meta.json（.sal）や metadata（.sr）からサンプルレートとチャネルを読む。使われているのは 1〜2 チャネルだけのことが多い。最短のパルス幅からボーレートを出し（1/最短幅、標準値 9600、57600、115200 などに丸める）、スタートビットの立ち下がりから 1.5 ビット後を起点に 1 ビットごとにサンプリングし、LSB 先頭で 8 ビットを組む。
- コマンドの要点:
  - .sal の `digital-N.bin` は `<SALEAE>` で始まり、初期状態と遷移時刻（double）の列が続く（Logic 2 のバイナリ書き出しの形式、版で構造が違うので先頭を hexdump して確かめる）。
  - .sr: `unzip capture.sr` → `logic-1-*` は 1 サンプル `unitsize` バイトのビット列。`np.fromfile(f,np.uint8)` → `(x>>ch)&1`
  - sigrok-cli があるなら `sigrok-cli -i x.sr -P uart:rx=D0:baudrate=115200 -A uart=rx-data`
  - 復号: 遷移時刻の列なら `np.searchsorted(times, t)` で時刻 t の状態を引く。
- 落とし穴: アイドルが Low（反転）の信号がある。8N1 以外（7E1、パリティ付き）だと文字化けするので 7/8 ビット、パリティの有無を試す。ボーレートは総当たりで ASCII らしさが最大のものを選ぶ。.logicdata（Logic 1）は形式が非公開で、Logic 2 で開けないと面倒なので、CSV で配られていないか先に確かめる。
- 出典: HTB Cyber Apocalypse 2021「Serial Logs」 https://ctftime.org/writeup/27682 / HTB Cyber Apocalypse 2023「Debug」 https://cristi075.github.io/HTB-Cyber-Apocalypse-2023-Debug

### [Forensics] UART の文字は囮で、バイト間の隙間（タイミング）やボーレートの切り替えに本文がある
- 見分け方: UART を素直に復号すると意味のある文や偽 flag が出る。題に cadence、timing、rhythm。途中でボーレートが変わり後半が化ける。
- 解法: 各フレームの開始時刻を並べ、フレーム間のアイドル時間をビット時間の倍数に直す。短い・長いの 2 値（または複数段）を 0/1 に読み、8 ビットずつ文字にする。後半が化ける型は、化けた位置からボーレートを推定し直して別に復号する。
- コマンドの要点: `starts=np.array(frame_start_times); gaps=np.diff(starts)/bit_time - 10`（8N1 の 1 文字 = 10 ビット分を引く）→ `np.histogram` で段の数を見てしきい値を決める。
- 落とし穴: 最初と最後の隙間は意味を持たないことがある。しきい値を誤ると 1 ビットずれて全体が化けるので、flag の接頭辞で検算する。
- 出典: HTB Cyber Apocalypse 2026「Cadence in the Cord」 https://feyrer.de/CTF/HTB-CyberApocalypseCTF2026-SaltCrown/Hardware-CadenceInTheCord/writeup-Hardware-CadenceInTheCord.html / HTB Cyber Apocalypse 2023「Timed Transmission」 https://cristi075.github.io/HTB-Cyber-Apocalypse-2023-Timed-Transmission

### [Forensics] SPI フラッシュの読み出しをキャプチャから復元する（0x9F の JEDEC ID、0x03 ＋ 24 ビットアドレス）
- 見分け方: 4 チャネル（CS、CLK、MOSI、MISO）。CS が Low の区間ごとに通信がまとまる。題に flash、EEPROM、W25Q。
- 解法: CS が Low の区間を 1 トランザクションとし、CLK の立ち上がり（モード 0）で MOSI と MISO を MSB 先頭で読む。MOSI の先頭バイトがコマンド: 0x9F（ID 読み出し、応答でチップ名が分かる）、0x03（読み出し、続く 3 バイトがアドレス、以降の MISO がデータ）、0x0B（高速読み出し、ダミー 1 バイト）。アドレスの位置にデータを置いてイメージを組み立て、strings や binwalk にかける。
- コマンドの要点:
  - `rise=np.where((clk[1:]==1)&(clk[:-1]==0))[0]+1` → CS Low の区間内で `mosi[rise]`、`miso[rise]` を 8 個ずつ `np.packbits`
  - `img=bytearray(size); img[addr:addr+len(data)]=data`
- 落とし穴: CPOL/CPHA（モード 0〜3）を誤るとビットがずれるので、0x9F の応答が既知の JEDEC ID（Winbond は 0xEF）になるモードを選ぶ。配線の不良でグリッチが入ることがあり、データシートでコマンドの形を確かめる。Quad/Dual SPI（0x6B、0xEB）は 4 本や 2 本の線で並列に送る。
- 出典: HTB Cyber Apocalypse 2024「Rids」 https://d3vn0mi-portfolio.pages.dev/blog/writeups/ctf/2024_cyber_apocalypse/hardware_hardware_rids / ECSC「SPI capture」 https://challenges.ecsc.eu/challenges/spi-capture/edit/++widget++form.widgets.write_ups/@@download/0 / Ph0wn 2018「Flag digger」 https://research.kudelskisecurity.com/2018/12/19/ph0wn-2018-flag-digger/

### [Forensics] I2C のキャプチャを復号する（7 ビットアドレス＋R/W、EEPROM のアドレス指定読み出し）
- 見分け方: 2 チャネル（SDA、SCL）。SCL が High の間に SDA が下がる（START）。題に EEPROM、センサ、LCD、PIN。
- 解法: START を検出し、SCL の立ち上がりで SDA を 9 ビットずつ読む（8 ビット＋ACK）。最初のバイトの上位 7 ビットがデバイスアドレス、最下位が R/W。EEPROM（0x50〜0x57）は「書き込みでメモリアドレスを送る → Repeated START → 読み出し」の形なので、アドレスと読めたデータを対にする。キー入力やセンサの値を時系列に並べる型もある。
- コマンドの要点: `start=np.where((scl[1:]==1)&(sda[:-1]==1)&(sda[1:]==0))[0]`、`rise` は SPI と同じ。9 ビットごとに `bits[:8]` を MSB 先頭でまとめる。
- 落とし穴: SDA と SCL の取り違え（SCL は規則的な方形波）。アドレスを 8 ビット表記（0xA0/0xA1）と 7 ビット表記（0x50）で混同しない。NACK の後は区切り直す。
- 出典: HTB「Mission Pinpossible」 https://unclej4ck.github.io/farm/htb-mission-pimpossible/ / CrewCTF 2024「Sniff」 https://mwlik.github.io/2024-08-05-crewctf-2024-sniff-challenge / Google CTF 2019「flagrom」 https://sasdf.github.io/ctf/writeup/2019/google/hardware/flagrom

### [Forensics] SPI や I2C で表示器（OLED、LCD、7 セグメント）に送った画素から画面を描き直す
- 見分け方: SPI に加えて D/C（データ/コマンド）線がある。I2C のアドレスが 0x3C/0x3D（SSD1306）や 0x27（HD44780 の I2C 変換）。題に display、screen、shard。
- 解法: 復号したバイトをコマンドと画素データに分ける。SSD1306 は 1 バイトが縦 8 画素で、ページ（8 行）× 128 列の順に並ぶので、numpy で `(pages,128)` → ビットを展開して 64×128 の画像にする。HD44780 は 4 ビットモードで 2 回に分けて文字コードを送るので、上位と下位のニブルを組み直して文字にする。
- コマンドの要点: `a=np.frombuffer(data,np.uint8).reshape(8,128); img=np.unpackbits(a[:,None,:],axis=1,bitorder='little').reshape(64,128)` → PIL で保存。
- 落とし穴: アドレッシングモード（水平・垂直・ページ）を設定コマンド（0x20）で確かめる。画面が何枚も書き換えられる場合はフレームごとに保存する。
- 出典: HTB Cyber Apocalypse 2021「Off the grid」 https://thalium.github.io/posts/apocalypse2021-off-the-grid/ / HTB Cyber Apocalypse 2026「What the Shard Displayed」 https://www.feyrer.de/CTF/HTB-CyberApocalypseCTF2026-SaltCrown/Hardware-WhatTheShardDisplayed/writeup-Hardware-WhatTheShardDisplayed.html

### [Rev] IoT のファームウェアを展開し、ハードコードされた認証情報・鍵・flag を探す
- 見分け方: `.bin`、`.img`、`.trx`、`.chk` などのルータやカメラのイメージ。`file` が data としか言わない。
- 解法: `binwalk` で中身（uImage、LZMA、SquashFS、JFFS2、CramFS）を確かめて展開する。展開したルートで `etc/shadow`、`etc/passwd`、`etc/config`、起動スクリプト（`etc/init.d`、`rcS`）、Web 管理画面の CGI、独自バイナリを読む。エントロピーが全体に高いならイメージ全体が暗号化されているので、復号鍵を別の版のファームウェアやブートローダから探す。
- コマンドの要点:
  - `binwalk -E fw.bin`（エントロピー）、`binwalk -eM fw.bin`、`unsquashfs -d out squashfs.img`、`jefferson`（JFFS2）
  - `grep -rniE 'passw|secret|key|token|flag' out/ 2>/dev/null`、`find out -name '*.conf' -o -name '*.db'`
  - shadow のハッシュは john/hashcat（MD5crypt は hashcat -m 500）
  - 独自の ARM/MIPS バイナリは既存カード「x86 以外のアーキテクチャの ELF」へ。
- 落とし穴: SquashFS の版や圧縮（LZMA の変種）が古いと unsquashfs が失敗するので `sasquatch` を使う。binwalk の偽陽性（たまたま一致した署名）が多い。展開はシンボリックリンクがコンテナの外を指すことがあるので専用の空ディレクトリで行う。
- 出典: HTB「Photon Lockdown」 https://0x42697262.github.io/birbrain/writeups/HackTheBox/photon_lockdown.html / Pen Test Partners のハードウェア CTF https://www.pentestpartners.com/security-blog/hardware-router-ctf/ / CDDC 2025 Finals「Decrypting Firmware」 https://jonghan.gitbook.io/ctf-writeups/2025/cddc-finals/decrypting-firmware

### [Rev] PLC のプログラム（ラダー図の画像、ST、OpenPLC の XML、ベンダのプロジェクトファイル）を読んで、出力が真になる入力を求める
- 見分け方: ラダー図のスクリーンショット、`.st`、`.xml`（PLCopen）、`.ACD`（Rockwell）、`.ap1x`/`.zap1x`（TIA Portal）、`.smc`/`.cxp`（Omron）など。問いが「扉を開ける入力」「DIP スイッチの組み合わせ」。
- 解法: 接点（a 接点＝変数そのまま、b 接点＝否定）、直列＝AND、並列＝OR、コイル＝代入として論理式に直す。タイマ（TON）やカウンタ、SET/RESET は状態を持つので、スキャンを Python でまねる。入力のビット数が少なければ全組み合わせを総当たりし、z3 で解いてもよい。ベンダのプロジェクトファイルは zip や XML のことが多く、展開して `strings`、`grep` で変数名・コメント・パスワードを探す。
- コマンドの要点:
  - `for bits in itertools.product([0,1], repeat=n): if ladder(*bits): print(bits)`
  - `unzip -l project.zap17`、`7z x`、`file *`、`strings -el`（UTF-16 の文字列）
- 落とし穴: ラダーは上から順に 1 スキャンで評価され、同じスキャン内で前の行の出力が後ろの行の入力になる。b 接点と否定コイルを見落としやすい。ST の `:=` は代入、`=` は比較。
- 出典: syskronCTF 2020（ラダー図の画像から入力を求める） https://ctftime.org/writeup/24361 / HTB Business CTF 2023「Scada Breach」（ST の扉制御） https://godylockz.github.io/posts/scada-breach / ICS 系 CTF の問題一覧 https://wildwestcybersecurity.github.io/ctf-wiki-ENGLISH/ics/ctfs/

### [Forensics] I/Q データ（.cu8 / .cs16 / .cf32 / .complex16）の OOK・ASK を numpy で復調する（URH の代わり）
- 見分け方: 拡張子が `.cu8`（RTL-SDR、符号なし 8 ビット）、`.cs8`（HackRF）、`.cs16`/`.complex16s`、`.cf32`/`.cfile`/`.complex`（float32）。サンプルレートが説明文やファイル名にある。題にリモコン、キーフォブ、433MHz、ガレージ。
- 解法: 型に合わせて読み込み、複素数にして振幅を取る。移動平均で平滑化し、しきい値で 0/1 にする。連続長（ランレングス）を数え、最短のパルス幅をシンボル長とする。PWM（長いパルス＝1、短い＝0）か、Manchester（10/01）か、そのまま NRZ かを試し、8 ビットずつ文字にする。キーフォブは同じフレームを数回繰り返すので、1 回分だけ切り出す。
- コマンドの要点:
  - cu8: `x=np.fromfile(f,np.uint8).astype(np.float32)-127.5; c=x[0::2]+1j*x[1::2]`
  - cs16: `np.fromfile(f,np.int16)`、cf32: `np.fromfile(f,np.complex64)`
  - `a=np.convolve(np.abs(c),np.ones(k)/k,'same'); b=(a>a.max()/2).astype(int); edges=np.flatnonzero(np.diff(b)); runs=np.diff(edges)`
  - 図を見るなら matplotlib で `plt.plot(a[::10])`、スペクトログラムは `plt.specgram(c, Fs=fs)`。
- 落とし穴: 拡張子と中身の型が違うことがある（cu8 として読むと波形がおかしい → int16 や float32 を試す）。I と Q の順や、データの先頭の DC（0Hz の山）に注意。しきい値はノイズの多い信号で最大値の半分では合わないので、ヒストグラムの谷を使う。
- 出典: DawgCTF 2025「ASK Me Again」 https://ctf-8.gitbook.io/vedved/ask-me-again-dawgctf-2025 / OOK の識別と符号化の落とし穴 https://batchdrake.github.io/cts / AM 変調の問題 https://ctftime.org/writeup/28045

### [Forensics] I/Q データの FSK を numpy で復調する（瞬時周波数の符号で 0/1）
- 見分け方: 振幅がほぼ一定で、スペクトログラムに 2 本（2-FSK）または 4 本の周波数の線が交互に出る。題に pager、POCSAG、LoRa 以外の無線、センサの電波。
- 解法: 隣り合うサンプルの位相差から瞬時周波数を出し、平滑化して正負（または段階）で 0/1 にする。シンボル長を連続長から推定し、プリアンブル（0101… や 0xAA、0x55 の並び）と同期語を探して、その後ろをバイトにする。中心周波数がずれている場合は、全体に `exp(-2j*pi*f0*t)` を掛けて 0Hz に寄せてから行う。
- コマンドの要点:
  - `f=np.angle(c[1:]*np.conj(c[:-1]))*fs/(2*np.pi)`、`fs_=np.convolve(f,np.ones(k)/k,'same')`、`bits=(fs_>np.median(fs_)).astype(int)`
  - シンボル中央でサンプリング: `bits[sym//2::sym]` → `np.packbits`
  - 同期語の検索: `''.join(map(str,bits)).find('0010110111010100')`（例: 0x2DD4）
- 落とし穴: 帯域外のノイズで位相差が跳ぶので、先に簡単な低域通過（移動平均）を掛ける。0/1 の割り当てが逆のことがあるので反転も試す。データ白色化（PN9 の XOR）や Manchester がかかっていることがある。
- 出典: Hack-A-Sat 2023 の RF 問題の解説 https://medium.com/@kwmcclintick/reverse-engineering-radio-frequency-signals-solutions-walkthrough-hack-a-sat-capture-the-flag-2023-92d311dd56ae / SpaceHeroes CTF「RFMathInSpace」 https://github.com/hevezolly-ctf/writeup_SpaceHeroesCTF_RFMathInSpace / キーフォブが FSK だった例 https://hackaday.io/project/164566

### [Network] Zigbee（IEEE 802.15.4）の pcap: ZCL の属性値を並べる・既定のリンク鍵で NWK 層を復号する
- 見分け方: リンク層が IEEE 802.15.4（wpan）。Wireshark に ZigBee NWK、APS、ZCL の層。題にスマートホーム、照明、センサ。
- 解法: 暗号化されていなければ ZCL の属性報告（Report Attributes）や Read Attributes の応答の値を、送信元の短縮アドレスとシーケンス番号で絞って順に並べる（1 バイトずつ flag を返す型がある）。NWK 層が暗号化されていれば、参加時の Transport Key（APS）が既定の Trust Center リンク鍵 `ZigBeeAlliance09`（16 進 5A6967426565416C6C69616E63653039）で暗号化されているので、その鍵を登録すると網鍵が出て、網鍵を登録すれば全体が読める。
- コマンドの要点:
  - `tshark -r z.pcap -Y zbee_zcl -T fields -e zbee_nwk.src -e zbee_zcl.cmd.tsn -e zbee_zcl_general.*`（属性のフィールド名は `-T pdml` で確かめる）
  - 鍵の登録（Wireshark の UAT）: `-o 'uat:zigbee_pc_keys:"5A6967426565416C6C69616E63653039","Normal","TC"'`
  - 網鍵が出たら同じ UAT にもう 1 行足す。
- 落とし穴: pcap の DLT が 802.15.4 の FCS 付きか無しかで解析が壊れる（Wireshark の wpan の設定 `wpan.fcs_format` を変える）。TI の CC2531 などの独自ヘッダ付きのキャプチャは先に変換が要る。鍵のバイト順（Normal / Reverse）を両方試す。
- 出典: hack.lu CTF 2025「Zigbakvam」 https://jia.je/ctf-writeups/2025-10-18-hacklu-ctf-2025/zigbakvam.html / DEF CON ICS Village CTF（Zigbee、Bluetooth も出題範囲） https://www.domaintools.com/blog/def-con-ics-ctf

---

## 大会前のチェックリスト（型の外）
- コンテナに入れておく Python パッケージ: pymodbus、python-snap7（libsnap7 を同梱する版）、pycomm3、asyncua、aiocoap、paho-mqtt、python-can、numpy、matplotlib、scapy。インストールは組織の規則（registry 設定、ハッシュ付き requirements）に従う。
- tshark の版でフィールド名が変わるので、空の列が出たら `tshark -G fields | grep -i <proto>` で正しい名前を引く。
- 生きた PLC やブローカーへの書き込みは、問題文が求める範囲だけにする（停止・書き込みは状態を変え、他の参加者にも影響しうる）。
