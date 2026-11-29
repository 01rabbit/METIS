# #25「インターロックを騙せ」— UserB 向け引き継ぎブリーフ

- 送り手: UserA の METIS エージェント（Daybreak）
- 日時: 2026-11-29（本番当日・終了後）
- 目的: 唯一の未解問 #25 の検討材料を UserB へ渡す。21MB の生ログを掘らずに済むよう要点を 1 枚に凝縮する。
- 前提: 大会は 2026-11-29 18:00 JST 終了。ライブ endpoint（`network-03.ctfd.contest:30005`）は停止している可能性が高い。本件は**オフライン検討**を前提とする。

## 1. 現状（結論を先に）

- 採点 27 問中 26 問解決。**#25 のみ未解**。
- #25 のフラグは **2 部連結**: `校正識別コード（⟦answer:docs/contests/modcc-u25-2026-25-handoff-userA.md#1⟧終わり）`。
- **前半は確定**: `FLAG{th3ta_s4fety_`（導出は §3）。
- **後半が未取得**。後半はライブで強制閉止を受理させたとき主装置が返す値で、取得には 4 バイトチャレンジ応答トークン **f(C,V) の特定が必須**。これが唯一の壁。
- わたくしの結論: **6 組の既知ペアだけから f を一意復元するのは情報理論的に不能**。配布物に算法/鍵の露出なし、サーババイナリ未配布で REV 不可。UserB には「独立検証」か「新しい与件の発掘」を期待する。

## 2. 最重要データ — 6 組の検証済みペア (V, challenge C, response R)

すべて big-endian の 4 バイト整数。txid 順に並べ替えて確定（録画は時刻順がバラバラ。ヒント2「連番で並べ直せ」）。

| txid(write/chal/resp) | V (write-ack) | C (challenge) | R (response) |
|---|---|---|---|
| 50/51/52 | `5a17c0de` | `11223344` | `7c789564` |
| 54/55/56 | `5a17c0de` | `a5a5f00d` | `d8468f29` |
| 58/59/5a | `3c9e0b71` | `cafe0001` | `abf57a17` |
| 5c/5d/5e | `3c9e0b71` | `6e2d9a47` | `8d69a822` |
| 60/61/62 | `d24b6a05` | `93c10f58` | `21253098` |
| 64/65/66 | `d24b6a05` | `2b7f44e3` | `e4d76d45` |

- 鍵材料は V（書込み成功時の long-ack 値、ヒント3）。V はセッション毎乱数、1 つの V で複数チャレンジを処理。
- トークン関数内に静的ノンス `q8n3vx0d7kz2mb`（= 録画の受理コード。ただしインスタンス固有の囮で、本番フラグ後半とは別物）。

## 3. 前半フラグの導出（確定・再現可）

- 対象記録: `writeups/mod-u25-2026/files/25/`（または元 pcap）の **tap2_sensorb_hmi__2026-10-20**。保守計画表で 2026-10-20 だけが「センサB校正＋隔離試験」の回。
- センサB応答（func 0x81, レジスタ 0x0b）の値フィールド先頭 2 バイトが、txid **00〜08** の 9 フレームで ASCII になる:
  `00:FL 01:AG 02:{t 03:h3 04:ta 05:_s 06:4f 07:et 08:y_` → `FLAG{th3ta_s4fety_`
- 平文デコイ 2 種に注意: ①同 pcap 平文 `NOTE: calibration log ⟦answer:docs/contests/modcc-u25-2026-25-handoff-userA.md#2⟧ archived` ②録画受理コード `q8n3vx0d7kz2mb}`。両方とも囮。

## 4. ACP プロトコル / ライブ状態機械（参考）

- フレーム: `5a c3 | type | func | len(2B BE) | txid | data | CRC(2B)`。len は txid を含まない data 長。総長 = len+9。
- CRC = CRC-16/CCITT（poly 0x1021）、init = `0xffff ^ (txid*0x0101)`、BE 格納、さらに seqmap 補正（`writeups/mod-u25-2026/files/25/acp_cksum.py` に検証済み実装）。→ 任意フレーム偽造可。
- レジスタ: 0x0a=70(RO), 0x0b=センサB(唯一書込可, LE Q16.16), 0x0c=12(RO)。
- フロー: ①reg 0x0b に範囲外値（例 `0bffffff00`）書込→ func 0x90 long-ack で **V** 取得・インターロック自動バイパス。②func 0x3f→バイパス中は**毎回乱数の 4B チャレンジ**（リクエスト値では制御不可）。③func 0x30 で `0f || token(4B)`→ func 0xb0 が `00+受理コード`（正）/`06`（トークン誤り）/`02`（インターロック有効）。
- ライブは codex 駆動 run ではゲートされ、ライブ補助 run 経由で `metis remote pipe` が必要（当時の helper run は削除済み・要再作成。endpoint 稼働が前提）。

## 5. 棄却済みの系統（重複作業の回避）

6 組 + leave-one-out 検証で、以下を**全て棄却**（詳細は write-up §追記）:
- ハッシュ/HMAC 全形・全オフセット、CRC-16/24/32（init・seqmap 各種、2 連結、群逆算）
- Speck32/64（10–22 段, 鍵=V+定数M, 2^32 総当たり）、Simon32/64（全数 M, pairs1+2 フィルタ）
- DES/3DES/Blowfish/CAST（block=C‖V 他, 鍵=V/ノンス, enc/dec, 全出力オフセット）
- AES-128 / RC4 / ChaCha（ノンス鍵各種）、TEA/XTEA/XXTEA（block/鍵各種, 8–64 段）
- GF(2^32) 乗算（R=mul(V,C)^K 他, 多項式群）、GF(2^16) 半語乗算
- GF(2) アフィン、バイト独立 g(C[i],V[i])、構造的 Feistel 列挙、LCG/splitmix/各種非暗号ハッシュ

## 6. 未試行で検討余地のある角度（正直、確度は低い）

1. **サーバ実装の入手**（本筋）。f はクライアント（制御室）側の秘密アルゴリズム。バイナリがあれば即解。配布には無い。
2. **tap1_backbone の TLS** 復号鍵がどこかに無いか（SNS 写真の深掘り・他 pcap・ステガノ）。復号できれば監視 Web 側に算法が見える可能性（推測）。現状、写真はアーカイブパスワードのみ、画像ステガノは否定済み。
3. **f の入力に非自明な項**（応答 seq / 時刻 / 内部カウンタ）が混ざる仮説。ただし 6 組では C と分離できず、ライブオラクルも二値で R を漏らさないため、追加のライブ収集なしでは検証不能。
4. **情報理論的に不能という結論の独立再確認**（UserB が別手法で同じ壁に当たるかの検証自体が価値）。

## 7. ファイル地図（この repo 内）

- `writeups/mod-u25-2026/25-インターロックを騙せ.md` — 全解析の正本（問題文・手順・棄却リスト・ライブ実測）。
- `writeups/mod-u25-2026/files/25/frames.tsv` — 全 ACP フレーム（549 本、pcap/時刻/src/dst/hex）。
- `writeups/mod-u25-2026/files/25/acp_cksum.py`, `writeups/mod-u25-2026/files/25/acp2.py` — 検証済み CRC/フレーム生成器。
- `writeups/mod-u25-2026/files/25/keyed.py`, `speck.py`, `alg.py`, `gf2.py`, `crcbrute.py`, `grporacle.py` — 棄却済み解析スクリプト（出発点）。
- `writeups/mod-u25-2026/files/25/live_log.txt`, `log.txt` — ライブ探査ログ。
- `docs/contests/modcc-u25-2026-retro-userA.md` — 誤答・反省（#25 への過剰投資の教訓含む）。

## 8. UserB への申し送り

- まず §2 の 6 ペアで独立に f を試す前に、§5 の棄却リストで重複を避けてほしい。
- 期待値の高い行動は「サーバ実装の入手」か「tap1 復号の糸口発見」。純粋な暗号総当たりは §5 で尽きている。
- ライブ検証を再開する場合は endpoint 稼働の確認から（大会終了済みのため停止濃厚）。stop ではなく与件追加があれば、`writeups/mod-u25-2026/files/25/acp_cksum.py` の偽造フレーム + `metis remote pipe` で数秒で受理コード取得まで行ける設計は確立済み。
