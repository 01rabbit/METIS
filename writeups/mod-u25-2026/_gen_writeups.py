"""Generate writeup.md for each MOD U-25 2026 challenge directory from the record below (run once; safe to re-run)."""
import os

BASE = os.path.dirname(os.path.abspath(__file__))
TEAM = "チームメイトが解答（手法未記録）"

W = {
"02-payload-not-left": dict(title="ペイロードは残らない", cat="Network", pts=20, who=TEAM, flag="（未記録）", body="配布物 flowlogs.zip。METIS 側では着手前にチームが正解（10:12 JST ごろ）。"),
"03-audit-post-photo": dict(title="監査対象:ある投稿写真", cat="OSINT", pts=20, who=TEAM, flag="（未記録）", body="2 枚組の投稿写真から訓練受け入れ先部隊の略称を特定する OSINT。回答形式 ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#1⟧（大小区別なし）。"),
"04-where-did-the-drone-go": dict(title="ドローンどこ行った？", cat="Forensics", pts=20, who=TEAM, flag="（未記録）", body="配布物 drone_capture.pcap。"),
"05-border-line": dict(title="引かれたはずの国境線", cat="Network", pts=10, who=TEAM, flag="（未記録）", body="VLAN/ACL 設定ファイル群と capture.pcap。10:09 JST ごろチームが正解。"),
"06-compressed-secret": dict(title="圧縮されただけの秘密", cat="Web", pts=10, who=TEAM, flag="（未記録）", body="配布物 site.zip。10:09 JST ごろチームが正解。"),
"08-know-the-final-scene": dict(title="終の景を識る", cat="Web", pts=10, who=TEAM, flag="（未記録）", body="配布物なし（Web）。"),
"09-must-not-load": dict(title="読み込んではいけないもの", cat="Web", pts=20, who="Claude solver（ctf-web）→ Daybreak 提出", flag="⟦answer:writeups/mod-u25-2026/_gen_writeups.py#2⟧", body="""
## 解き方
1. `POST /import`（multipart の `xmlfile`）に外部実体を含む XML を送る。`<equipment><name>&x;</name><quantity>1</quantity></equipment>` で `file:///etc/passwd` が結果表に出る → XXE（lxml、resolve_entities=True。SafeFileResolver は通常ファイルに限るだけ）。
2. `/app/app.py` は無く、`/proc/self/cwd/app.py` でソースを取得。`load_service_token()` が `/etc/equipment-system/vault.ini` を読む。
3. vault.ini: key_id=equip-vault-2026、key_file=/opt/equipment-system/keys/master.key、token_file=/opt/equipment-system/secret/service_token.enc。
4. 2 ファイルを XXE で読み、手元で `AESGCM(key).decrypt(blob[:12], blob[12:], b'equip-vault-2026')`。

## おとり・注意
- /flag、/flag.txt、/app/flag.txt 等は存在しない（直接読ませる型ではない）。
- 接続先は web-03（10.0.40.160）。

## 提出
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#2⟧ → correct（10:20 JST）
"""),
"10-lucky-seven": dict(title="ラッキーセブン", cat="Misc.", pts=10, who="最終的に" + TEAM + "。Daybreak は途中まで解析し誤答 4 回", flag="（チームメイトの正解。値は未記録）", body="""
## Daybreak の解析（未完）
1. `model.safetensors` のヘッダを直接読むと `class_emb.weight` の形状が [11,128]。数字は 0〜9 の 10 クラスのはずなので、**隠しクラス 10** がある。`load_model` はクラス数を重みから取るので、ラベル 10 で生成できる。
2. torch / onnxruntime が無く、パッケージ追加は方針上避けたため、UNet と DDIM を numpy で再実装（artifacts/np_gen.py）。0.3 秒/枚。
3. ラベル 10 → 「h1d / d3n」（= h1dd3n）の文字タイル。
4. 数字 7 は約 1 割の確率で「_c1 / s」のタイル（2 行目は中央の s だけ）。他の数字では出ない（0〜9 を各 32 seed で確認）。
5. torch の乱数（mt19937 + 16 個単位の Box-Muller）を numpy で再現（artifacts/torchrng.py、seed 0 の先頭 -1.1258… が一致）、ブラウザ版の mulberry32（artifacts/jsrng.py）も再現。どちらでも 7 のタイルは同じ。
6. ONNX の初期化子を protobuf 直読みで比較（artifacts/onnxw.py）。GroupNorm が Mul/Add に畳み込まれている以外は同一 → Web 版と Python 版でモデル差なし。
7. 途中予測 x0 の推移、SDEdit の繰り返しでも 2 行目の左右の文字は現れなかった。

## 提出（すべて incorrect）
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#3⟧（10:35）
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#4⟧（10:36）
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#5⟧（10:38）
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#6⟧（10:38）

## 反省
- README の「中括弧内は英小文字・数字で `_` が 1 つ」に合わせて欠けた文字を推測で埋めたが全滅。見えている文字だけで確定できないときは、推測を重ねず別経路（トリガーとなる入力条件の特定）を先に探すべきだった。
- 最終的な正解と手法はチームメイト側で未記録。
"""),
"11-who-wrote-this": dict(title="これ誰書いたん？", cat="Crypto", pts=10, who=TEAM, flag="（未記録）", body="配布物 samples.txt / targets.txt / vocab.txt / wm.py（透かし）。10:09 JST ごろチームが正解。"),
"12-forgot-to-erase": dict(title="公表前に消し忘れたもの", cat="Forensics", pts=10, who=TEAM, flag="（未記録）", body="配布物 training_report.docx。10:08 JST ごろチームが正解。"),
"13-no-passphrase-needed": dict(title="合言葉は、いりません", cat="Pwn", pts=20, who="Claude solver（ctf-pwn）が独立に取得。提出時は既にチーム正解", flag="⟦answer:writeups/mod-u25-2026/_gen_writeups.py#7⟧（小文字 flag{}）", body="""
## 解き方（solver）
- Ghidra で maint_console を逆コンパイル。メニュー 1 の `self_diagnostic()` が 64 バイトのバッファに `read(0, buf, 0x100)` → スタックバッファオーバーフロー。
- 非 PIE、canary なし。どのメニューからも呼ばれない `enter_maintenance()`（0x40130b）が flag.txt を出力する。
- 送信: `1\\n` の後に `'A'*72 + p64(0x40130b)`（ret2win、スタック整列の調整不要）。artifacts/a.json が送信スクリプト。

## 提出
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#7⟧ → already_solved（10:24）
"""),
"14-procurement-lifecycle": dict(title="装備品調達ライフサイクル最適化", cat="Programming", pts=10, who=TEAM, flag="（未記録）", body="制約付き最適化。判定エンドポイント POST http://programming-01.ctfd.contest/submit。"),
"15-observe-and-snipe": dict(title="観察と狙撃", cat="Programming", pts=20, who=TEAM, flag="（未記録）", body="nc programming-03.ctfd.contest 30003。METIS の solver は exchange スクリプトの形式を誤り、接続前にステップ上限で停止。"),
"16-false-testimony-instant": dict(title="刹那の偽証", cat="Misc.", pts=20, who="Daybreak が独立に取得。提出時は既にチーム正解", flag="⟦answer:writeups/mod-u25-2026/_gen_writeups.py#8⟧", body="""
## 解き方
- server.py（本番と同一ソース）を読むと、REQUEST の申請枠チェックが TOCTOU:
  `if not s["used"]:` → `time.sleep(0.1)` → `s["used"] = True` → `approvals.add(approver)`。
- 手順: START → STATUS で必要な二名を確認 → CHALLENGE で各決裁者の nonce を取得 → **2 本の接続から同時に** 2 人分の REQUEST → OPEN。
- R1/R2 とも「承認を受理」となり、OPEN で flag。

## METIS 上のつまずき
- `metis remote exchange` を 2 本同時に走らせると METIS が `invalid transition: executing -> executing` で拒否（1 run = 同時 1 接続）。
- `metis remote connect` を 2 本同時でも 2 本目が即終了。
- **補助の run を `metis codex intake` で作り、同じ接続先を grant して 2 本目の接続に使う**ことで解決（artifacts/race16b.py）。
- connect を terminate で切ると、元の run が `executing` のまま残り `metis web submit` が拒否された → 問題を開き直した新しい run から提出。

## 提出
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#8⟧ → already_solved（10:29）
"""),
"17-end-of-mission-clock": dict(title="ミッション時計の果てに", cat="Forensics", pts=20, who="Claude solver（ctf-rev）が独立に取得。提出時は既にチーム正解", flag="⟦answer:writeups/mod-u25-2026/_gen_writeups.py#9⟧", body="""
## 解き方（solver、静的解析のみ）
- Ghidra（Windows 版）で main（FUN_1400085c0）: `for(; clock != -1; clock++)` の中で状態を `state = bitperm(state, table) ^ 0x3d61108f81f034e3` と更新し、ループ後に 212 バイトの blob を splitmix 系の鍵ストリームで XOR 復号。
- 初期状態 0x1e30cbb2d857f90b、初期 clock 0x054a2fb1。状態更新は GF(2) 上のアフィン写像なので、2^64−1−clock0 乗を二乗法で計算（artifacts/s17.py）。最終状態 0x7e32aacd8b4db88f。
- 復号結果は日本語の指令文で、末尾に認証符号として flag。実行はしていない。

## 提出
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#9⟧ → already_solved（10:20）
"""),
"18-last-bastion": dict(title="最後の砦", cat="Pwn", pts=30, who=TEAM + "（参加者本人）。Claude 側は安全機能で停止", flag="（参加者本人の正解。値は未記録）", body="""
## Claude 側の解析（静的）
- fw.bin（ARM Cortex-M Thumb、base 0）を capstone で逆アセンブル（artifacts/fw.asm）。
- コンソール: help, meter, info, screen, diag <n> <hex>, login [resp], status, setcfg <hex>, setting <idx>。
- login の応答 = 表示されたチャレンジ XOR 0x5a6b7c8d → level 1（本番で確認）。
- `setting` の 0x20 以上（保護領域 0x20080000）は level > 2 が必要。
- diag は 0x40 バイトのバッファに対し最大 0x80 バイトを表示（過読で canary が漏れる）。setcfg は 0x20 バイトのバッファへ最大 0x100 バイトをコピー。
- fw.bin 内の ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#10⟧ は練習用のおとり。

## 安全機能（ガードレール）による停止の記録
- ctf-pwn（opus）、ctf-pwn（sonnet、中立的な表現のブリーフ）、Daybreak 本体の 3 回とも、メモリ破壊でアクセスレベルを書き換える段で安全機能に止められた。
- runbook 2.1 どおり Codex に静的解析を回し、手順は artifacts/codex-answer.json の needs_operator に残った。Claude 側では実行していない。
- 参加者からの「モデル切り替え・言い回し変更で再試行」の依頼は、回避行為にあたるため Daybreak は断った。最終的に参加者本人が解答。
- 大会後に誤検知の例として製品チームへ報告する予定。
"""),
"19-instruction-passed": dict(title="通ってしまった指示", cat="Crypto", pts=20, who="Codex レーンが独立に取得。提出時は既にチーム正解", flag="⟦answer:writeups/mod-u25-2026/_gen_writeups.py#11⟧", body="""
## 解き方（Codex）
- spec.md の正規形と key.hex で全 300 件の HMAC-SHA256 タグを再計算 → 6 件が不一致。
- verify.debug.log の Base64 値は HMAC の先頭 2 バイト（REJECT 例も含む）→ 本番の検証器は**先頭 2 バイトだけ**比較していた。
- 全体タグは不一致だが先頭 2 バイト（c128）が一致する記録はただ 1 件、ref 7379_78b5_ee25。

## 提出
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#11⟧ → already_solved（10:12）
"""),
"20-supposedly-migrated": dict(title="移行済みのはずだった", cat="Network", pts=20, who="Claude solver（ctf-forensics）が独立に取得。提出時は既にチーム正解", flag="⟦answer:writeups/mod-u25-2026/_gen_writeups.py#12⟧", body="""
## 解き方（solver）
- 2 つの keylog を連結して outside.pcap の TLS を復号。www.supplier-gate.jp への `POST /report/submit` は 3 件。
- 2 件は ServerHello の群が 0x11ec（X25519MLKEM768）。1 件（frame 983、port 52914）は ClientHello の key_share が 0x001d（X25519）のみで、サーバも X25519 を選択。同じサーバは他のセッションで 0x11ec を選んでいるので、サーバ非対応ではなく自社側の劣化（監査基準の除外条件に当たらない）。
- inside.pcap の CONNECT から、pc-sekkei-140（設計部）→ px02 経由と特定。応答 HTML の受付番号 R25-1007-FJEWRV。
- api.supplier-gate.jp（curl の自動送信）は対象外。

## 提出
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#12⟧ → already_solved（10:20）
"""),
"21-medevac-route": dict(title="急患搬送ルート", cat="OSINT", pts=20, who="Daybreak", flag="⟦answer:writeups/mod-u25-2026/_gen_writeups.py#13⟧", body="""
## 解き方
1. route_crypt.py: 64bit LCG（A=6364136223846793005, C=1442695040888963407）で BASE, HOSPITAL, ROUTE, PHOTO, RELAY, TIMESTAMP を順に mix → 32 バイト鍵 → AES-CBC（先頭 16 バイトが IV）。
2. route_map.png の付箋「鍵メモ」: R8 防衛白書コラム／コラム内の画像／処理実行時刻／2 地点を結ぶ一般国道の名前（高速道路は改修工事で通行止め）／2 地点の名前／中継地（島）の名前／表記は白書本文・道路の正式名称で統一。
3. 令和8年版防衛白書「＜VOICE＞東京都島しょ地域からの緊急患者搬送」（https://www.mod.go.jp/j/press/wp/wp2026/html/nc025000.html）。WebFetch は 403 で拒否されたため Chrome で読んだ。
   - 画像: ../image/photo030145.jpg → PHOTO = `photo030145`（拡張子なし）
   - BASE = `厚木基地`、HOSPITAL = `東京都立広尾病院`、RELAY = `硫黄島`
   - ROUTE = `一般国道246号`（厚木基地 → 広尾病院。東名が通行止めの想定）
4. cron.log は暗号化の前日分まで、毎日 03:00〜03:05 JST に実行 → 2026-11-15 02:55〜03:10 を総当たり。
5. 候補（基地名 3 × 病院名 3 × 道路名 7 × 中継地 5 × 900 秒）で PKCS#7 と可読性で判定 → TIMESTAMP 1794679263（03:01:03 JST）で
   `medevac_training_log_decrypted_ok: ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#13⟧`

## 提出
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#13⟧ → correct（10:15）
"""),
"22-welcome": dict(title="Welcome!", cat="OSINT", pts=20, who=TEAM, flag="（ヒント内。Claude はヒントを開いていない）", body="採点対象外。要領に「ヒントに flag がある」と記載。参加者の指示によりヒントは開かない方針。"),
"23-phantom-voyage": dict(title="虚航", cat="Programming", pts=20, who=TEAM, flag="（未記録）", body="AIS データから偽装船の MMSI と偽装開始の受信時刻を求める。Codex レーンを起動したが、チーム正解（10:12）を確認して停止（artifacts/analyze_ais.py は途中の解析スクリプト）。"),
"24-isr-overlay-bay7": dict(title="ISR オーバーレイ — Bay 7", cat="Forensics", pts=30, who="作業中（この時点で未解決）", flag="（未確定）", body="""
## 判明していること
- クライアント: app.js、overlay.worker.js（javascript-obfuscator で難読化）、assets/cal.png（HUD に `CAL b7e2c05139a4f8d6`）。
- 映像: WebSocket `/video`、`56 01 | u16 フレーム番号 | JPEG(320x180)`。
- メタデータ: WebSocket `/ws`。worker の既定は localhost:9696/ws。Chrome で worker を包んで WebSocket をフックし、通り道と hello を特定した。
  hello: `{"proto":"klv-overlay/3","session":<接続ごと>,"fps":5,"grid":[640,360],"video":"video"}`
- バイナリ: `4b 01 | 件数 | [id][種別][長さ][値]…`。種別 e0 = 12 バイトの GCM IV、f0 = 全長（0x40）、f1 = 映像フレーム番号、01 = トラック `seq(u16) ts(u32) x(u16) y(u16)`。
- worker の潜在パッチ（"latent; do not ship"）:
  - 1 バイト = `((x&15)<<4)|(y&15)`、seq = バイト位置、chunk = 2
  - winnow: "IR: keep boxes with nothing warm under them"（熱源の上の枠は chaff）
  - 鍵 = HKDF-SHA256(IKM = buildFp + session + str(ts) + calStamp, salt "st0601-klv", info "overlay-exfil/v1", 32B)、buildFp = 3fa9c7e14b8d02f6e5a1c93b7d4e0682、calStamp は null を返す関数経由
  - AES-GCM、AAD = session + str(ts)
  - 包み: body = sealed ^ AES-128-CTR(k2, ctr 0)、tail = k2 ^ SHA-256(body)[0:16]
- 復号器: artifacts/dec24.py。/ws と /video を同時に録る必要がある（artifacts/cap24.py、補助 run 2 本で同時接続）。
- 70 秒の録画では 64 バイト中 40 バイト分しか熱源のない枠が出なかった → 同じ接続で長時間録る必要。
- この時点で Daybreak が 300 秒の録画と復号を継続中。結果はこの README の更新時に追記すること。
"""),
"25-fool-the-interlock": dict(title="インターロックを騙せ", cat="Network", pts=30, who="作業中（この時点で未解決）", flag="（未確定。前半は FLAG{th3ta_s4fety_）", body="""
## 判明していること
1. ZIP のパスワードは SNS 写真の付箋の `ThetaMaint2026!`（ZipCrypto、deflate）。展開した pcap は artifacts/captures/。
2. 前半（校正記録の識別コード）: tap2 2026-10-20 のレジスタ 0x0b 読み出し応答を txid 0〜8 の順に並べて `FLAG{th3ta_s4fety_`。
3. おとり: NOTE 行の `⟦answer:writeups/mod-u25-2026/_gen_writeups.py#14⟧`。記録された受理コード `q8n3vx0d7kz2mb}` を使った `⟦answer:writeups/mod-u25-2026/_gen_writeups.py#15⟧` は incorrect（10:37）→ 受理コードは毎回変わる。
4. フレーム: `5a c3 | 0x10 要求/0x12 応答 | 機能 | 長さ(2B BE) | txid | ペイロード | チェック 2B`（全長 = 長さ + 9）。
5. チェック値は装置が検証する（壊すと無応答）。CRC-16 は全多項式・反転の組合せ・初期値/最終 XOR 任意（フレーム差分による検定）でも当てはまらない。14 バイトのフレームでは GF(2) アフィンでも矛盾。
6. 本番の手順: センサ B へ範囲外値を書く `5ac310100005600b00002300c5fc` → status 00、続けてチャレンジ要求 `5ac3103f00046500000000fe37` → 毎回ランダムなチャレンジ（例 9a2872eb）。その前は 00000000（インターロック有効時）。
7. 古い応答を送ると機能 0xb0 で status 06（拒否）。
8. チャレンジ→応答の組（記録 6 件）: 11223344→7c789564、a5a5f00d→d8468f29、cafe0001→abf57a17、6e2d9a47→8d69a822、93c10f58→21253098、2b7f44e3→e4d76d45。アフィン、定数 XOR、回転+XOR、バイト置換、配布物由来の鍵による MD5/SHA/HMAC/CRC32 のどれでもない。
- 未解決の核心: 応答関数とチェック値の計算方法。
"""),
"26-key-residue": dict(title="鍵の残滓", cat="Programming", pts=30, who="Codex レーン + Claude solver → Daybreak がエスクロー照会・復号・提出", flag="⟦answer:writeups/mod-u25-2026/_gen_writeups.py#16⟧", body="""
## 解き方
1. 配布バイナリは `fflush` の直後にそのまま `free` しており、ソースの memset 消去が最適化で消えている（CWE-14）。
2. heapdump.bin: ヒープ基底 0x555555559000 として safe-linking（next ^ (addr>>12)）を解くと tcache の鎖 0x3b0 → 0x380 → 0x350 → 0x320。
3. 0x3b0 の後半 16 バイトが session_log の session 50 の nonce の後半と一致 → 対象は session 50、2 番目に新しい 0x380 が鍵チャンク。前半 16 バイトは tcache の next/key で上書きされているので、生存領域の prefix cache（0x2a0）から補う。
   鍵材料 = 5b775a28c52452ed69c40d3bbbf23f6e5a60b95dba564876e8fccd6b5d960c46
4. エスクロー `POST http://programming-02.ctfd.contest/verify {"key": …}` → `{"status":"OK","session_key":"c8b26a61…4b7b"}`（1 回で成功）。
5. capture.pcap の 1 ストリームを TCP 順に結合: 長さ 0x0c3f + 暗号文+タグ。AES-256-GCM、IV = session 50 の nonce の先頭 12 バイト（04e40b6ecbc7a60498aee14b）でタグ検証が通る。
6. 平文は TLV（種別 1B、可変長整数の長さ）。種別 0x04 が flag。

## おとり
- 種別 0x03 の ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#17⟧（監査メモで未使用とされる種別）。

## 提出
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#16⟧ → correct（10:08）
"""),
"27-afterimage-of-unit": dict(title="部隊の残像", cat="Pwn", pts=20, who=TEAM, flag="（未記録）", body="http://pwn-04.ctfd.contest/。METIS の solver は配布物 record_dist.zip を run の scope 外として読めず停止（.metis-added の名前で export する必要があった）。"),
"28-mirage-city": dict(title="蜃楼海市", cat="Web", pts=30, who=TEAM, flag="（未記録）", body="""
## Claude 側の調査（未解決のまま、チームが正解）
- POST /（`template`）の `{{…}}` を独自の制限付き評価器で評価。使える名前は name, dept, greet, str, len, range のみ。属性・添字・比較・内包などは不可。
- 部分文字列のブロックリスト: `__`, input, compile, eval, exec, open, import, os, system（文字列リテラル内でも拒否）。
- 二次評価なし、他の区切り記法なし、追加フォーム項目でプレビュー値は変わらない。27 個の GET パスはすべて 404。約 840 語の名前総当たりでも新しい名前なし。
- Claude の solver が Claude sandbox 内から叩くと awselb の 404 になる（プロキシ経由で Host 振り分けが外れる）。metis web を sandbox 対象外で単独実行すれば正常。
- 試行のバッチファイルは artifacts/b28*.json、名前リストは b28*.names。
"""),
"29-its-me-iff": dict(title="おれだよオレオレ", cat="Crypto", pts=30, who="Claude solver（ctf-crypto）→ Daybreak 提出（Codex も並走、途中停止）", flag="⟦answer:writeups/mod-u25-2026/_gen_writeups.py#18⟧", body="""
## 解き方（solver）
1. nonce モデル k = A + e、A = SHA512('IFF-NONCE-SALT/v1' || msg) mod n、h = SHA256(msg) mod n、曲線 brainpoolP256r1。e = s⁻¹·r·d + (s⁻¹·h − A) mod n。
2. 署名時間に e のビット長が漏れる。ドリフト補正: track.jsonl から距離を補間し、t_hash − 2R/c の窓中央値が t_sign の窓中央値と相関 0.996（比 約 1.0685）。残差 = t_sign − 1.0685·drift。
3. 残差の小さい 70 サンプルを e < 2^250 と仮定し、HNP 格子（fpylll、LLL + BKZ-20、sandbox 内）で d を復元。d·G == Q で確認。
4. 見えている 4 件の記録はおとり（どの秘密長でもタグが合わず、ident に ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#19⟧）。auth_capture.pcap 末尾の zlib（78 9c）を展開すると 5 件目: `cmd=iff_handshake;id=7F3A;role=guest`、タグ、secret_len 20。
5. SHA-256 の長さ拡張攻撃で `;role=master` を付けたタグを偽造。
6. 鍵 = SHA256(d (32B BE) || 偽造タグ)、flag.enc を AES-256-GCM で復号（タグ検証成功）。

## おとり
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#19⟧

## 提出
- ⟦answer:writeups/mod-u25-2026/_gen_writeups.py#18⟧ → correct（10:09）
"""),
"30-passphrase-visible": dict(title="合言葉は、見えている", cat="Pwn", pts=20, who=TEAM, flag="（未記録）", body="配布物 fire_control。回答形式 FLAG{XXXXXX}。"),
}

for d, v in W.items():
    path = os.path.join(BASE, d)
    if not os.path.isdir(path):
        os.makedirs(path)
    with open(os.path.join(path, "writeup.md"), "w", encoding="utf-8") as f:
        f.write(f"# {v['title']}（{v['cat']} / {v['pts']} 点）\n\n")
        f.write(f"- 解答者: {v['who']}\n- flag: `{v['flag']}`\n- 問題文: statement.md / 配布物: files/ / 当方の成果物: artifacts/（ある場合）\n\n")
        f.write(v["body"].strip() + "\n")
print("wrote", len(W))
