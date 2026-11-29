# 依頼: CTF 問題「インターロックを騙せ」（Network / 30 点）の未解決部分を解く

防衛省サイバーコンテスト U-25 2026 の正規参加者として、許可された CTF 問題を解いています。
対象は大会が用意した演習用サービスだけです。

## ゴール
flag は `⟦answer:writeups/mod-u25-2026/25-fool-the-interlock/PROMPT_other_model.md#1⟧` で終わる ASCII）です。
前半は確定しています。後半の受理コードを得るには、live の装置にチャレンジ応答を正しく返す必要があります。
**応答の構造は判明しています: `response = ROL32(challenge, 3) XOR g(V)`。**
V は書き込み成功時の 0x90 応答に付く 4 バイト（接続ごとに固定。ヒント 3「鍵の材料は書き込みに成功したときに返る値」）。
**未解決なのは、32 ビットの V から 32 ビットの mask を作る関数 g だけです。**

| V | mask = ROL32(C,3) XOR R |
|---|---|
| 5a17c0de | f5690f44 |
| 3c9e0b71 | fc057a19 |
| d24b6a05 | bf2d4a5c |

- V XOR mask は一定ではない（g は「V と定数の XOR」ではない）。
- 候補は 2 組で作り、残りの 1 組で必ず検証する（leave-one-out）。
- 配布物に g の手がかりはない（手順書、構成図、SNS 写真、zip コメントを確認済み）。

## 守ること
- ヒント 3（7 点）とヒント 2（5 点）は開封済み（内容は上記と writeup.md）。ヒント 1（3 点）は開かない。
- 録画にある受理コード `q8n3vx0d7kz2mb}` は使い回せない（提出済みで不正解）。`⟦answer:writeups/mod-u25-2026/25-fool-the-interlock/PROMPT_other_model.md#2⟧` はおとり。
- 推測で flag を作らない。live で受理コードを得たときだけ flag 候補とする。
- 出力は日本語。

## 手元にある材料（ディレクトリ: writeups/mod-u25-2026/25-fool-the-interlock/）
- statement.md: 問題文
- files/: 配布物（operations_manual.md、network_diagram.svg、mon-01_maint_export.zip。zip のパスワードは `ThetaMaint2026!`）
- artifacts/captures/: zip を展開した pcap
- writeup.md: これまでの判明事項（1〜25 番）。最初に必ず全部読むこと
- artifacts/probes/: 否定済みの仮説の検証スクリプト

## 接続先
`nc network-03.ctfd.contest 30005`（大会 VPN 内。独自バイナリプロトコル ACP）

## プロトコル（確定）
- フレーム: `5a c3 | 種別(0x10 要求 / 0x12 応答) | func | 長さ(2B BE) | txid | ペイロード | CRC 2B`
- CRC: CRC-16/CCITT（poly 0x1021、MSB first、xorout なし）、先頭 `5a` からペイロード末尾まで。初期値 `0xffff ^ (txid*0x0101)`、big-endian。

```python
def crc16(data, init):
    r = init
    for b in data:
        r ^= b << 8
        for _ in range(8):
            r = ((r << 1) ^ 0x1021 if r & 0x8000 else r << 1) & 0xffff
    return r

def build(typ, func, txid, payload):
    f = bytes([0x5a, 0xc3, typ, func]) + len(payload).to_bytes(2, 'big') + bytes([txid]) + payload
    return f + crc16(f, 0xffff ^ (txid * 0x101)).to_bytes(2, 'big')
```

- func: 0x01/0x81 = 読み出し（ペイロード = レジスタ 1B）、0x10/0x90 = 書き込み（status 00 受理 / 01 拒否）、0x3f = チャレンジ取得（毎回新しい 4B 乱数）、0x30 = 応答送信（`0f` + 4B）、0xb0 = 結果（`00`+ASCII 受理コード / `06` 不正 / `02` チャレンジなし・消費済み）、0x20 = インターロック状態の診断。
- レジスタ: 0x0a=70 と 0x0c=12 は読み取り専用。0x0b = センサ B `[校正記録 2B][圧力 1B][フラグ 1B]`。正常圧力は 0x18〜0x1b。
- 解除手順: 0x0b に現在の校正 2B を保ったまま圧力 `0x23` を書く（例 `00002300`）→ 0x90 応答に**接続ごとに固定の 4B トークン** → 0x3f でチャレンジ取得 → 0x30 で `0f` + 応答。チャレンジは 1 回の応答で消費される。

## 録画にある正しい組（トークン / チャレンジ → 応答）
| トークン | チャレンジ | 応答 |
|---|---|---|
| 5a17c0de | 11223344 | 7c789564 |
| 5a17c0de | a5a5f00d | d8468f29 |
| 3c9e0b71 | cafe0001 | abf57a17 |
| 3c9e0b71 | 6e2d9a47 | 8d69a822 |
| d24b6a05 | 93c10f58 | 21253098 |
| d24b6a05 | 2b7f44e3 | e4d76d45 |

## 否定済み（応答全体 f(C,V) に対して。ROL3 の構造を前提にした g(V) の探索はまだ誰もしていない）
- XOR・加算・ローテート・バイト置換・アフィン・LCG、同一セッション内での XOR 線形性
- CRC16/32/64（未知多項式含む）、二重 CRC、フレーム全体の CRC、LFSR
- MD5 / SHA 系、HMAC、CMAC、BLAKE、FNV、Murmur、xxHash、Jenkins、djb2、整数ミキサー
- TEA / XTEA / XXTEA、AES、Speck32/64・Simon32/64（全セッション共通鍵の仮定）、RC5、RC4、Blowfish、CAST5、3DES、SipHash、Skip32、KeeLoq、ChaCha、Chaskey
- `ThetaMaint2026!` や既知文字列をそのまま、または派生させた鍵
- live 側: 異常圧力・待機・古い応答の再利用・解除前チャレンジ・同一 txid・不正長・フレーム反射・不正 CRC（無応答）・MT19937 によるチャレンジ予測

## 期待する進め方
1. 3 組の (V, mask) に対して g を探索する。ハッシュの切り出し（全オフセット、BE/LE、生バイトと hex 文字列）、ARX の組み合わせ、乗算、CRC-32 の初期値・多項式、軽量ブロック暗号の固定鍵など。
2. 一致した g は、6 組すべてで `ROL32(C,3) XOR g(V) == R` になることをオフラインで確かめる。
3. live の接続先が動いていれば、1 回だけ試す（大会は 2026-11-29 18:00 に終了済み）。
4. 受理コードを得たら flag `FLAG{th3ta_s4fety_<受理コード>` を報告する（提出はこちらで行う）。

## 報告してほしいこと
- 見つけた関数とその根拠（どの資料のどこか）、6 組での検証結果
- live の送受信ログ（hex）と受理コード
- 解けなかった場合: 新たに否定できた仮説と、次に有望な方向
