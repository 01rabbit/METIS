# Time Travelers' OTP

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | time-travelers-otp |
| カテゴリ | web |
| 配点 | 4.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 10:03 JST） |
| Flag | `⟦answer:alpacahack-daily/time-travelers-otp.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, totp, otp, javascript-quirk, time, faketime |
| 問題URL | https://alpacahack.com/daily/challenges/time-travelers-otp |
| METIS run | `e1e3cfbfb5d34894b11ba3078ef82437` |

## 概要

同じ FLAG を持つ2コンテナ（通常時刻の current と faketime で西暦6000年以降に進めた future）が動く TOTP 認証。current の /setup が sha1(flag) 由来の TOTP secret を漏らす。future の /auth に正しいコードを送れば flag が返る。サーバの HOTP 実装には JS ビット演算の癖があり、カウンタの上位32bitが常に0になる。これを再現してコードを計算した。

## 解析

compose では current と future の2インスタンスが別ポートで起動し、future は faketime +128849018790s で動く。TOTP secret は sha1(flag) なので両者で同一。current の GET /setup は otpAuthUrl（secret 含む）を返す。hotp() は counter & 0xffffffff00000000 で上位語を作るが、JS のビット演算は32bit整数に変換されるため上位語は常に0となり、下位語は counter mod 2^32 になる。future の counter は約4.3e9 で 2^32 を超えるため、標準の TOTP 実装ではコードが一致しない。

## 解法

1. 一方のインスタンスの /setup から otpAuthUrl の secret を取得する。
2. もう一方（future）の時刻を、/setup への 404 応答の Date ヘッダから取得する。
3. 上位0・下位 (t//30) mod 2^32 の8バイトカウンタで HMAC-SHA1 の HOTP を計算し、future の /auth に POST する。
どちらが future か不明だったため、ソルバーを両方の順序で実行して成功した方を採用した。

```python
c = (t // 30) & 0xffffffff   # high word = 0 (JS quirk)
h = hmac.new(key, struct.pack('>II', 0, c), hashlib.sha1).digest()
o = h[19] & 15
code = str((struct.unpack('>I', h[o:o+4])[0] & 0x7fffffff) % 10**6).zfill(6)
```

## 使用したスクリプト

- [time-travelers-otp-solver.py](files/time-travele/time-travelers-otp-solver.py)

## 学び・再利用できる手法

- JS のビット演算子は32bit符号付き整数に変換するため、64bit 値のマスク処理は壊れる。
- サーバの時刻は HTTP の Date ヘッダから取れる（エラー応答でも可）。
- 複数インスタンスの役割が不明なら両順序を試す。

- **JS ビット演算の32bit切り詰めを再現した HOTP/TOTP コード生成**（web）: JavaScript で 64bit カウンタを & やシフトで分割すると32bit整数化により上位語が0・下位語が mod 2^32 になる。サーバ実装の癖を再現してカウンタを組み、一致するワンタイムコードを計算する。
  - 適用条件: サーバの OTP 実装が JS のビット演算でカウンタを分割しており、カウンタ値が 2^32 を超える（時刻が極端に未来など）こと。secret が判明していること。
- **同一 secret を共有する別インスタンスからの OTP secret 取得と HTTP Date ヘッダによる時刻同期**（web）: secret が共通の別インスタンスの setup 情報から OTP secret を得る。標的サーバの時刻はエラー応答も含む Date ヘッダで取得し、その時刻でコードを生成する。
  - 適用条件: 複数インスタンスが同じ秘密値から OTP secret を導出し、いずれかで secret が露出していること。標的の時刻がずれている場合。

## METISの記録

- 期間: 2026-11-23 09:21 JST 〜 2026-11-23 10:03 JST
- 使用アクション数: 10（official_flag_submission_browser ×1, read_only_artifact_analysis ×9）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 10:03 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,556 | `3eaca5199a528e25742dec9360725c8a3b9c87cf6dd68258859f10b7db224f50` |
| 01-00-time-travelers-otp.tar.gz | 6,467 | `7e19712e04d2ac8ab4f77a6b72adbf07993be449f92c237f47652c8559d69608` |
| .metis-derived/38f0f7233ae048cdaee64062c6c3c359.bin | 30,720 | `c8f1158192335125e69d00b56b96ac77dd4d7cec2d378020e75bc556f5651787` |
| .metis-derived/8779768dd8c8442381e0da0ee094cbf1.bin | 30,720 | `c8f1158192335125e69d00b56b96ac77dd4d7cec2d378020e75bc556f5651787` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
