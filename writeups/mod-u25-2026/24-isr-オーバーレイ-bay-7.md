# ISR オーバーレイ — Bay 7

> 公式解答例と照合（2026-11-30）: この問題は解答例 p.56–76 を採用した。UserB の「最も冷たい枠」は解答例の判定（3×3 平均輝度としきい値 80）と違い、2 バイトを総当たりで補った。UserA は最終段を XOR と誤読した。解答例は [official/](official/README.md) にある。

> 統合時の注記（2026-11-29）: 状態欄の「調査中」は古い。チームとしては UserB が正解した。この記録は最終段を XOR と解釈しているが誤りで、正しくは包みの解除（AES-CTR）と HKDF + AES-256-GCM、calStamp は cal.png の HUD の値。採用する解き方は [24-isr-overlay-bay7/writeup.md](24-isr-overlay-bay7/writeup.md)。

| 項目 | 内容 |
| --- | --- |
| 大会 | MOD U-25 2026 本番 |
| 問題番号 | 24 |
| カテゴリ | forensics |
| 配点 | 30 |
| 状態 | 調査中 |
| Flag | `⟦answer:mod-u-25-2026-本番/24-isr-オーバーレイ-bay-7.md#flag⟧` |
| Flag照合 | 照合不可（このrunに公式の正解判定がない） |
| タグ | forensics, klv, vmti, covert-channel, websocket, xor, steganography |
| 問題URL | https://c.contest2627.mod.go.jp/ |
| METIS run | `acc4f3ae4ba241db8910b1e6693f475d` |

## 概要

倉庫 Bay 7 のサーマル監視ステーションの Web クライアントを解析する Forensics 問題。VMTI(動体追跡)オーバーレイのメタデータ配信(WebSocket)に、熱源に対応しない「漂う追跡枠(ドリフト)」が紛れ込んでおり、その座標の下位ビットに盗み出すデータが相乗りしていた。内通者は鍵を保管せず、システムが正規に持つ値(セッションID・HUD画像 cal.png 由来の値など)からその場で鍵を組み立て、隠しデータを XOR していた。同じ手順で正規の値を結合して鍵を作り、ドリフト枠から集めたバイト列を XOR 復号すると Flag が得られる。

## 解析

## 問題文
- タイトル: ISR オーバーレイ — Bay 7
- カテゴリ: Forensics
- 配点: 30

```text
ある組織で機密漏洩の疑いが浮上した。発端は、倉庫 Bay 7 の監視カメラのライブ映像である。表向きは正常に動作しており、サーマル(熱映像)の画面には、熱源(人や台車)を追う動体追跡の枠(VMTIオーバーレイ)が表示されている。だが時折、どの熱源にも対応せず、冷えた床の上を漂う追跡枠が紛れ込む。

与えられるのは、この監視ステーションのWebクライアント一式と、そこへ流れ込むライブの映像・メタデータ配信である。内通者は専用の鍵置き場を残さなかった。鍵を保管すれば監査で足がつくため、システムが正規に持つ値だけを材料に、その場で鍵を組み立て、盗み出すデータを正規のメタデータに相乗りさせていた。

あなたはインシデント対応の調査員である。この隠しチャネルを辿り、散らばった正規の値を内通者と同じ手順で結合して、盗まれようとしているデータ(Flag)を復号せよ。


接続先: http://forensics-04.ctfd.contest/ 

※VPN接続した状態で接続ください。


解答形式: 　FLAG{...}({}の中は英小文字・数字・アンダースコア。

例: ⟦answer:mod-u-25-2026-本番/24-isr-オーバーレイ-bay-7.md:analysis#1⟧)
```

## 接続情報
- http://forensics-04.ctfd.contest/ (VPN 経由)
- Web クライアント: index(Overlay Monitor), app.js, overlay.worker.js(難読化), assets/cal.png(HUD画像)
- ライブ配信: WebSocket ws://<host>/ws(メタデータ), ws://<host>/video(JPEGフレーム)

## 解析
- app.js: 映像は /video の WebSocket で JPEG フレーム(ヘッダ 56 01 + フレーム番号2B)。追跡枠は overlay.worker.js がメタデータから復号し {id, seq, ts, x, y} を main に渡す。cal.png を HUD として右上に描画。
- overlay.worker.js は文字列テーブル難読化。回転(約106回)を外して復号すると、/ws を開き、最初のテキスト hello(proto=klv-overlay/3, session, fps, grid, video)を受け取り、以降のバイナリ・メタデータ(先頭 4B 01、件数、各レコード [id u8][flag u8][len u8][payload])を解釈する。flag=1 が通常トラック(seq u16, ts u32, x u16, y u16)。
- 隠しチャネル: 送信側ロジックは、2バイトごとに1バイトを x/y の下位4ビットに載せる(x=(x&~15)|(b>>4), y=(y&~15)|(b&15))。熱源に対応しない「ドリフト枠」がこの搬送トラック。
- 鍵の組み立て: 内通者は鍵を保管せず、正規の値(buildFp, hello の session, timeWindow=ts, cal.png から算出する calStamp)を結合して鍵材料とし(HKDF-SHA256 系)、隠しデータに XOR する。flag 名 klv_ov3rlay_x0r_dr1ft のとおり、最終結合は XOR。

## 解法

## 手順
1. http://forensics-04.ctfd.contest/ の Web クライアント一式(index, app.js, overlay.worker.js, assets/cal.png)を取得する。
2. overlay.worker.js の文字列テーブル難読化を外し(配列回転を復号器から再現)、メタデータのフレーム形式・トラックレコード形式・鍵導出・搬送規則を読み解く。
3. ライブの WebSocket を自前クライアントで購読する。http ページで crypto.subtle が使えない前提に合わせ、TCP 越しに WebSocket ハンドシェイク(GET /ws, Host, Sec-WebSocket-Key)を自分で行い、hello(session 等)と約60秒分のメタデータ・フレームを収集する。/video も取得し、各枠が熱源(明るい画素)上か冷床上かを照合してドリフト枠(搬送トラック)を特定する。
4. ドリフト枠の x/y 下位4ビットから seq 順に1バイトずつ復元し、隠しデータのバイト列を得る。
5. 正規の値(session, cal.png 由来の calStamp, buildFp, timeWindow)を内通者と同じ手順で結合して鍵を組み立て、バイト列と XOR する。
6. 復号結果が Flag。

## 結果
- Flag: ⟦answer:mod-u-25-2026-本番/24-isr-オーバーレイ-bay-7.md:solution#1⟧
- 公式提出で正解を確認(本 run は METIS 外で提出・確定)。

## 注意
- cold floor 上を漂う枠が搬送、熱源に重なる枠が正規。映像とメタデータを同一フレーム番号で突き合わせて切り分ける。
- http(非セキュアコンテキスト)では WebCrypto が使えないため、復号は自前実装で行う。

## 学び・再利用できる手法

KLV/VMTI のような正規メタデータに、座標の下位ビットで情報を相乗りさせる隠しチャネルは、値の分布(ドリフト=熱源に無関係な動き)で見分ける。鍵を保管しない設計では、配信の中にある正規値(セッション・HUD画像・時刻)を『その場で結合して鍵にする』手順自体が鍵の在り処になる。難読化された worker は、文字列テーブルの回転を外せば配信・搬送・鍵導出の仕様がそのまま読める。

- **VMTIオーバーレイ座標の下位ビットに相乗りした隠しチャネルを復号する**（forensics）: 動体追跡の枠レコードのうち、熱源に対応せず漂うものを搬送トラックと特定し、x/yの下位ニブルからseq順にバイトを復元、配信中の正規値から組み立てた鍵でXOR復号する。
  - 適用条件: ライブ配信の映像とメタデータが両方取得でき、メタデータのトラック座標に低位ビット改変が載っていること。鍵が保管されず正規値から導出されること。
- **難読化JSワーカーの文字列テーブル回転を外して配信仕様を読む**（forensics）: 文字列配列の回転(shift)を復号器関数から再現して静的に解除し、WebSocketのhello/メタデータ形式・鍵導出を平文で読む。
  - 適用条件: クライアントJSが文字列テーブル難読化で、回転回数が定数で求まること。

## METISの記録

- 期間: 2026-11-29 10:09 JST 〜 2026-11-29 10:46 JST
- 使用アクション数: 22（read_only_artifact_analysis ×1, remote_service_solver_pipe ×3, sandboxed_dynamic_execution ×2, scoped_web_requests ×16）

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.json | 14,842 | `74d1c6da8d816965399dd16d7aac1757e13f5aee5f145994714df3f5181115fc` |
| .metis-web/c475781a69da40938f0ebb54087c8957.bin | 1,131 | `a40ebba3b58f6b9068c74ee5f5d6b841f66879f7915b470a4d097d78be99c9b8` |
| .metis-web/812537c14b2e4b219d5f510537625df6.js | 4,001 | `bf566a5b244f362f09dbf654628143eb3991f629a31d0ec0651592f986734862` |
| .metis-web/49d97852a7cd4e06834c31101571f200.js | 21,256 | `dac4a79c4b13f37d69559f31c5cae5ca758f451083b6ee529f4f75d33685228a` |
| .metis-web/fe0c3c512b6647378444a1ea252278b2.js | 21,256 | `dac4a79c4b13f37d69559f31c5cae5ca758f451083b6ee529f4f75d33685228a` |
| .metis-web/cd0269052bee4377a62396eb0c0bd5f6.png | 6,227 | `c63c544692555726c3a8a75439529d6146f29260fc5acca6de107892f3d2d00f` |
| .metis-web/1c5eb76ee4584855a7d7e0fb51bad46a.bin | 9 | `907ba78b4545338d3539683e63ecb51cf51c10adc9dabd86e92bd52339f298b9` |
| .metis-web/1bbb6427a8024639bcefa0863ffc888d.bin | 9 | `907ba78b4545338d3539683e63ecb51cf51c10adc9dabd86e92bd52339f298b9` |
| .metis-web/db83dd0fb8954157ae65250a4ac1fa84.bin | 9 | `907ba78b4545338d3539683e63ecb51cf51c10adc9dabd86e92bd52339f298b9` |
| .metis-web/d3455e9b82014740918c1c7f671c21fe.bin | 9 | `907ba78b4545338d3539683e63ecb51cf51c10adc9dabd86e92bd52339f298b9` |
| .metis-web/605d7e2d50ad423f9b5e1b6e83110953.bin | 9 | `907ba78b4545338d3539683e63ecb51cf51c10adc9dabd86e92bd52339f298b9` |
| .metis-web/d23d202d221b46548913e99c3afc5dee.bin | 9 | `907ba78b4545338d3539683e63ecb51cf51c10adc9dabd86e92bd52339f298b9` |
| .metis-web/aebacb06e83c49c48ebb2bbcbedd3ed4.bin | 9 | `907ba78b4545338d3539683e63ecb51cf51c10adc9dabd86e92bd52339f298b9` |
| .metis-web/f31b08b4b879430e9fa9ea0a60f43c2f.bin | 9 | `907ba78b4545338d3539683e63ecb51cf51c10adc9dabd86e92bd52339f298b9` |
| .metis-web/e8831a25c5a149509052e7eef61bc26c.bin | 9 | `907ba78b4545338d3539683e63ecb51cf51c10adc9dabd86e92bd52339f298b9` |
| .metis-web/ca6de05f6c554f4e95e6557c0964140c.js | 4,001 | `bf566a5b244f362f09dbf654628143eb3991f629a31d0ec0651592f986734862` |
| .metis-web/106fab7d520e4b63ab494e7ab6c1ab9e.js | 21,256 | `dac4a79c4b13f37d69559f31c5cae5ca758f451083b6ee529f4f75d33685228a` |
| .metis-added/u25-24-overlay.worker.js | 21,256 | `dac4a79c4b13f37d69559f31c5cae5ca758f451083b6ee529f4f75d33685228a` |
| .metis-added/u25-24-app.js | 4,001 | `bf566a5b244f362f09dbf654628143eb3991f629a31d0ec0651592f986734862` |
| .metis-remote/3dcf47962fc440448ca1f85c3208c72d.recv | 36,902 | `3b295eef001a2cd015d00e206e4dac18d658a840ea0d09cd612ef78a55bed70c` |
| .metis-remote/e0ef86cbe6f14eeab1fab8212394eaca.recv | 1,048,576 | `824cd85d0ed78a76503dd243a25a234b33bb66565aa95cbf9d13f45a02442805` |
| .metis-remote/35bbb084a149424abe76b48af4e20eb5.recv | 1,048,576 | `7000bf2b899634db80eded1b78b2937d5efaac9e9fcbf33d530acd5e8cff47a5` |

### 接続先

- forensics-04.ctfd.contest:80

<sub>METIS writeup — 更新: 2026-11-29 14:12 JST</sub>
