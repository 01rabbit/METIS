# ISR オーバーレイ — Bay 7 (forensics)

ある組織で機密漏洩の疑いが浮上した。発端は、倉庫 Bay 7 の監視カメラのライブ映像である。表向きは正常に動作しており、サーマル(熱映像)の画面には、熱源(人や台車)を追う動体追跡の枠(VMTIオーバーレイ)が表示されている。だが時折、どの熱源にも対応せず、冷えた床の上を漂う追跡枠が紛れ込む。

与えられるのは、この監視ステーションのWebクライアント一式と、そこへ流れ込むライブの映像・メタデータ配信である。内通者は専用の鍵置き場を残さなかった。鍵を保管すれば監査で足がつくため、システムが正規に持つ値だけを材料に、その場で鍵を組み立て、盗み出すデータを正規のメタデータに相乗りさせていた。

あなたはインシデント対応の調査員である。この隠しチャネルを辿り、散らばった正規の値を内通者と同じ手順で結合して、盗まれようとしているデータ(Flag)を復号せよ。


接続先: http://forensics-04.ctfd.contest/ 

※VPN接続した状態で接続ください。


解答形式: 　FLAG{...}({}の中は英小文字・数字・アンダースコア。

例: ⟦answer:writeups/mod-u25-2026/24-isr-overlay-bay7/artifacts/statement.md#1⟧)

Contest standard flag format: FLAG{...}
Files (in files/): 00-problem.json, .metis-web/121a7cd9a4c040f09da5673d5897ca3d.bin, .metis-web/59bee3b844894c7f8a1c972de812d721.js, .metis-web/54914682fb3d4aad99e20603dc771ae2.js, .metis-web/58f728e8ace048e8b0830e645026add5.png, .metis-remote/78f3cd76070649e8b01745db23b1c8dd.recv, .metis-remote/413b85d204cb4928acd2d91ca07579fa.json, .metis-remote/59d43d83dc994ff4921891f1da3c5e78.recv, .metis-remote/3558bc9861c24a78af20c17ad06b0d86.json, .metis-remote/0aba05410f8d4e7c8843b29cb84cd381.recv, .metis-remote/6fe63630d7e24f9db04925e818772f27.json, .metis-web/aa8ca85cc71d4d8ca163c4be1f42cffb.js, .metis-remote/69acf5502ffd4cb8b3b0becfc53cab60.recv, .metis-remote/0ec23da32fb549cba9b971a5e08f55f9.json, .metis-remote/c4fa962fd6704b4fa2ec3e03896adcdc.recv, .metis-remote/e25f6afb3c384b69ae08669b8533cfa4.json, .metis-remote/cbbd0aafd8a24953a16455afa89fbfe5.recv, .metis-remote/407bd4f3c57f4b0caa0fdc87f884dd86.json, .metis-remote/22f2620a575547d7b914f7f44c0de2a2.recv, .metis-remote/6ef33dbcf4ec4652a3c76b6a611ef63a.json

## Daybreak + solver findings (verified unless noted)
- Live client: http://forensics-04.ctfd.contest/ (app.js, overlay.worker.js obfuscated, assets/cal.png). Video WS /video: frames 0x56 0x01 + u16 frame index + JPEG (thermal). Metadata WS /ws: first text frame hello JSON {"proto":"klv-overlay/3","session":<32hex per connection>,"fps":5,"grid":[640,360],"video":"video"}, then binary frames.
- Deobfuscated worker: ./.metis-state/work/ov/deob/worker_deob2.js (deobfuscator .metis-state/work/ov/deob.py). Strings: buildFp='3fa9c7e14b8d02f6e5a1c93b7d4e0682', calStamp read via a function returning null in this build (HUD cal.png shows CAL b7e2c05139a4f8d6), HKDF salt 'st0601-klv', info 'overlay-exfil/v1', SHA-256, AES-GCM tag 128, AAD = session||String(ts). Key = HKDF(IKM=buildFp||session||str(ts)||calStamp, 32B). Encrypt fn _0x38c363 takes iv as parameter; its call site is absent in the worker (IV source unknown). Package transform _0xac434c: k2 = tail XOR SHA256(body)[0:16]; sealed = AES-128-CTR(k2, zero counter, body); output body||tail.
- /ws binary frame: 29-byte header (4b 01, u8 count at 2, u16 BE at 4 = 0x02f0, u16 at 26 increments per frame), then 13-byte records [01 0a 00][id u8][ts u32 BE][x u16 BE][y u16 BE][tail u8]. Worker emits {t:'tracks', frame:<video frame no>, tracks:[{id,seq,ts,x,y}]}. Hypothesis: hidden byte per record = ((x&15)<<4)|(y&15).
- Captured sample: ./.metis-state/work/ov/meta2/.metis-remote_22f2620a575547d7b914f7f44c0de2a2.recv (session f8105ed3d2461ee4f7bb800f84827bb2, 678 records / 97 frames, ids 0..63 with gaps 4-11,34-37,50-53). Majority byte stream: .metis-state/work/ov/stream.json.
- GCM tag never validated so far (tried N=40..64, calStamp null/''/HUD value, several IV guesses). LIKELY ERROR: all tracks were mixed. Only ghost tracks (boxes over the cold floor, no thermal hotspot in the matching /video JPEG frame) carry the payload — real heat-source tracks are noise. Filter (winnow) them using the JPEG at the record's frame number, and order by seq. Also re-derive the IV from legitimate values (header fields, session, ts, buildFp, frame counter) per the worker code.
- Endpoint for live capture (operator only): raw TCP forensics-04.ctfd.contest:80 granted to run 98791270b3b74bf09e4f9df242911d74; if you need a fresh capture with matching /video frames, output the exact procedure for the operator.
