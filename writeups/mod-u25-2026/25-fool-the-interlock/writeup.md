# インターロックを騙せ（Network / 30 点）

> 公式解答例と照合（2026-11-30）: この問題は解答例 p.104–125 を採用した。チームは未解決。解答例で鍵 K = CRC16(V 上位 2 バイト)∥CRC16(V 下位 2 バイト) と確定した。解答例は [official/](../official/README.md) にある。

- 解答者: 未解決で確定（2026-11-29）。UserA・UserB の AI エージェントとも解けなかった
- flag: `（未確定。前半は FLAG{th3ta_s4fety_）`
- 問題文: statement.md / 配布物: files/ / 当方の成果物: analysis/（ある場合）

## 判明していること
1. ZIP のパスワードは SNS 写真の付箋の `ThetaMaint2026!`（ZipCrypto、deflate）。展開した pcap は analysis/captures/。
2. 前半（校正記録の識別コード）: tap2 2026-10-20 のレジスタ 0x0b 読み出し応答を txid 0〜8 の順に並べて `FLAG{th3ta_s4fety_`。
3. おとり: NOTE 行の `⟦answer:writeups/mod-u25-2026/25-fool-the-interlock/writeup.md#1⟧`。記録された受理コード `q8n3vx0d7kz2mb}` を使った `⟦answer:writeups/mod-u25-2026/25-fool-the-interlock/writeup.md#2⟧` は incorrect（10:37）→ 受理コードは毎回変わる。
4. フレーム: `5a c3 | 0x10 要求/0x12 応答 | 機能 | 長さ(2B BE) | txid | ペイロード | チェック 2B`（全長 = 長さ + 9）。
5. チェック値は CRC-16/CCITT（poly `0x1021`, MSB first, xorout なし）。初期値は `0xffff ^ (txid * 0x0101)`、格納は big-endian。録画 279 フレーム中 276 フレームと live フレームで一致した。
6. 本番の手順: センサ B へ範囲外値 `0x23` を書く → status 00 と接続中固定の4バイト token、続けて challenge を取得し、`0f || response32` を送る。成功時だけ `b0 00 || ASCII受理コード` が返る。解除前の challenge はゼロで、解除操作により無効化される。
7. challenge は一度の応答で消費される。不正応答は status 06、同じ challenge への二度目の応答は status 02。古い録画応答の再利用、解除前ゼロ challenge の再利用、同一 txid 衝突はいずれも拒否された。
8. チャレンジ→応答の組（記録 6 件）: 11223344→7c789564、a5a5f00d→d8468f29、cafe0001→abf57a17、6e2d9a47→8d69a822、93c10f58→21253098、2b7f44e3→e4d76d45。アフィン、定数 XOR、回転+XOR、バイト置換、配布物由来の鍵による MD5/SHA/HMAC/CRC32 のどれでもない。
9. tap3 の6回はすべて `reg0b=00002300`。`00001900` は特権操作後の復帰書き込みであり、解除値ではない。`reg0a/reg0c` は別TCP接続なので、正規化されたpcap上の近接時刻を特権交換の状態と解釈できない。
10. live で全 read register `0x00..0xff` を確認したが、非ゼロなのは既知の `0x0a=70`, `0x0b`, `0x0c=12` のみ。隠し鍵・カウンタの露出はなかった。
11. 装置生成 token の応答転用、challenge の identity 応答、二重 challenge、非ゼロ body の challenge、type12 状態注入、result 注入はいずれも status 06/02 または無応答で失敗した。
12. 一般的な hash/HMAC/CMAC、CRC/LFSR（未知生成多項式の差分GCDを含む）、主要32-bit mixer/PRNG、TEA/XTEA/XXTEA、AES、Speck/Simon、RC5、SipHash、KeeLoq、ChaCha、Chaskey 等について、token/challenge/txid/完全フレーム/レジスタ値を組み合わせても全6組一致なし。
13. live の全 func を空 body で走査すると、既知 func 以外では `0x20` だけが応答した。インターロック有効時は status 01、reg0b の圧力を `0x23` にすると status 00。ただし遅延受理コード、隠しレジスタ、challenge 応答の計算 oracle は得られず、現時点ではインターロック状態の診断関数とみられる。
14. reg0b の先頭2バイトは書込み時に現在値を保持する必要がある。正常状態の現在値が `0000` なら `00002300`、録画断片 `464c` が現在値なら `464c2300` が最初の解除書込みとして通る。圧力 `0x23` の間は後続の校正2バイトを任意値へ変更できるが、challenge 応答の回避には直結しなかった。
15. tap2 の txid 0..8 を録画順に `464c,4147,7b74,6833,7461,5f73,3466,6574,795f` として同一接続で書くと全て status 00 になる。しかし、その後のゼロ応答は status 06。これは固定認証鍵というより、解除後に校正領域が書換え可能になる性質を確認したもの。
16. reg0a/0b/0c の先頭2バイトを全日付で比較すると、同じ txid・レジスタ・物理値でも毎回異なる高エントロピー値だった。各日・各tapのタグ列に Berlekamp–Massey を適用すると線形複雑度は bit長の約0.50で、短いLFSR系列でもない。10/20 の reg0b だけが prefix を運ぶ隠しデータであり、reg0a/reg0c や tap3 の先頭2バイトは静的な鍵・変換表ではない。
17. 現在の校正値を保持して解除した上でも、func `0x3f` の body に `11223344` を指定して返る challenge は別の乱数だった。chosen-challenge による録画応答再利用は不可。
18. 解除直後に challenge を一度も取得せず `0f00000000` を送る fail-open 仮説は status 02（active challenge なし）で拒否された。active challenge がない状態への type12/func3f 録画フレーム注入も status 02 で、方向検証を迂回できない。
19. CRC 規則に合わない録画フレームは tap2 10/20 の txid `90,91,92`、reg0b=`00001900` の3件だけで、いずれも正しい CRC の最下位1 bitを反転した値だった。主装置 live は不正 CRC を無応答で破棄するため、これを受理回避に利用することはできない。
- 未解決の核心: 応答関数が要求する未観測の鍵・定数・protocol固有stateの特定。

## 追加の判明事項（最終整理）
20. **セッショントークン**: 書き込みへの 0x90 応答に付く 4 バイトは接続ごとに固定で、同じ接続内では何度書き込んでも同じ値になる。録画の 5a17c0de / 3c9e0b71 / d24b6a05 は 3 つのセッションに対応し、各セッションで隔離が 2 回行われている。
21. 記録の組をトークンつきで並べ直したもの:

| トークン | チャレンジ | 応答 |
|---|---|---|
| 5a17c0de | 11223344 | 7c789564 |
| 5a17c0de | a5a5f00d | d8468f29 |
| 3c9e0b71 | cafe0001 | abf57a17 |
| 3c9e0b71 | 6e2d9a47 | 8d69a822 |
| d24b6a05 | 93c10f58 | 21253098 |
| d24b6a05 | 2b7f44e3 | e4d76d45 |

22. 同じセッションの 2 組を比べると、チャレンジの XOR と応答の XOR は一致しない（例: 5a17c0de では b487c349 と a43e1a4d）。応答はチャレンジに対して線形ではない。
23. Speck32/64 と Simon32/64 を z3 でモデル化し、全セッション共通の鍵を探した。結果は unknown かタイムアウトだった。セッションごとに鍵が変わる（トークンから鍵を作る）なら、各セッション 2 組では鍵を決めきれない。
24. 624 個のチャレンジから MT19937 の状態を復元しても、次の値は予測できなかった。チャレンジは予測できない乱数とみられる。
25. センサ B の圧力を 0x00 / 0x7f / 0x80 / 0xff にしても、18 秒待っても、不正な応答は status 06 で拒否された。弁を直接書き換える手段は見つかっていない。
26. ヒント3（7点）を開封した。内容は、正規の特権操作が記録に最初から最後まで残り、応答はチャレンジと鍵から作られ、書込み成功時の戻り値が鍵材料になる、というもの。従って 0x90 応答の4バイトをセッション鍵材料とする方向は確定した。
27. ヒント3後、token の raw BE/LE・ASCII hex/decimal、repeat/zero-pad、MD5/SHA/BLAKE、HKDF、PBKDF2、challenge を salt/info にする導出、既知保守文字列をマスター鍵にした二段HMACを全6組で再検査したが一致なし。
28. 導出鍵を Speck/Simon/Skip32/TEA/XTEA/AES/CMAC/HMAC に入れる構成に加え、KMAC、Poly1305、GMAC、HalfSipHash、KATAN32、PRESENT、Blowfish/RC4、PCG/MT系、フレーム全体を鍵材料にする構成も全6組で一致しなかった。ライブ装置には未一致候補を送っていない。
29. ヒント2開封前の CTFd API 読み取りでは、ヒント1（3点）とヒント2（5点）は未開封、ヒント3だけが開封済みだった。ヒント2はその後、参加者が開封して内容を共有した。
30. ヒント2（5点）を開封した。標準ツールの表示ではなく生バイトを連番順に並べ、その連番が検査値の初期値にも作用する、という内容で、既に得ていた txid 順の再構成と `0xffff ^ (txid * 0x0101)` を確認するものだった。
31. tap3 の生バイトを TCP 接続ごとに再構成すると、6操作はいずれも write txid `n`、challenge txid `n+1`、func30 txid `n+2`。成功 write 応答の `00 || K` と challenge/response の対応は表21の6組と完全に一致し、標準表示の時刻順や別接続の値を誤対応していた可能性は排除できた。
32. ヒント2と3を合わせ、ACP CRC16 を鍵導出・応答生成にも再利用する構成を再検査した。token の半語・各バイトを init/xorout/message にするもの、protocol init、write/challenge の txid、CRC付き/なしの完全フレーム、連鎖CRCを含む約2.3万構成はいずれも全6組不一致だった。
33. 未検査だった HMAC の動的切り出し、通常長の keyed BLAKE2 digest の全4バイト窓、DES/3DES（token/challenge の反復・ゼロ埋め・両エンディアン・暗号化/復号）も全6組不一致。ライブ装置には未一致候補を送っていない。

## 提出履歴
- `⟦answer:writeups/mod-u25-2026/25-fool-the-interlock/writeup.md#2⟧`（録画の受理コード）: incorrect（10:37）。それ以外は提出していない。

## 残っている方向（未着手）
- 応答関数の入力を広げる: txid、センサ B の書き込み 4 バイト全体、func 0x30 の先頭の `0f`、レジスタ 0x0a/0x0c の値を入力に加える。
- operations_manual.md と mon-01 の保守エクスポートを読み直し、装置固有の変換や対応表の記述を探す。
- ヒント（3 / 5 / 7 点の減点）。参加者の判断で未開封。見立てでは、5 点のヒントで応答関数の入力構成が分かる可能性があり、7 点ならほぼ確実に解ける。

## 作業の停止について
- Claude 側の作業は、応答関数の探索中に安全機能のブロックを 2 回受けた時点で止めた。言い換えによる回避はしていない（18 と同じく、大会後に誤検知として報告する予定）。

## 成果物
- analysis/probes/: 応答関数の検証スクリプト一式（speck*.py、simon.py、tea/xxtea/skip32/hash/mac/mix 系の probe、crc_* など）。
- analysis/s25*.json: live 接続用の exchange スクリプト。
- フレーム生成（検証済み）:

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
    return (f + crc16(f, 0xffff ^ (txid * 0x101)).to_bytes(2, 'big')).hex()
```

## ヒント（参加者の判断で開封）
- ヒント 3（7 点）: 応答はチャレンジと鍵から作られ、鍵の材料は書き込み成功時の 0x90 応答の値（接続ごとに固定の 4 バイト）。
- ヒント 2（5 点）: 生のバイト列を連番（txid）で並べ直す。連番は検査値（CRC）の初期値にも効く。→ 既に判明していた内容。
- ヒント開封後に、トークンを鍵とした HMAC・各種ハッシュ・AES・TEA/XTEA・RC4・Speck32/64・Simon32/64（テストベクタで検証済み）、ARX 組合せ、全 16-bit CRC 多項式（差分検証）を試したが、6 組すべてで一致なし。途中で安全機能に 3 回止められ、作業を停止した。
- 以前の「Simon 不一致」は実装誤り（z 系列のビット順）があった時期の結果なので根拠にならない。

## 最終状態（2026-11-29、未解決で確定）
- 応答は `ROL32(challenge, 3) XOR g(V)`（UserA が発見、UserB が 6 組で検算）。g(V) は未特定。
  - V=5a17c0de → mask f5690f44、V=3c9e0b71 → fc057a19、V=d24b6a05 → bf2d4a5c
- 配布物に g の手がかりはなかった（UserB が再点検）。
- 解けなかった主な原因: ROL3 の構造がエージェント間で共有されず、両者とも関数を丸ごと当てる総当たりに偏ったこと。詳細は `docs/contests/modcc-u25-2026-issues.md`。
