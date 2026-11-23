# You are my friend

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | you-are-my-friend |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:05 JST） |
| Flag | `⟦answer:alpacahack-daily/you-are-my-friend.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | xor, rot13, bruteforce |
| 問題URL | https://alpacahack.com/daily/challenges/you-are-my-friend |
| METIS run | `6f6e5cfe23684a9e99bf60f2bb3bccc6` |

## 概要

ROT13した平文を、先頭のみ1バイト鍵でXOR、以降は直前の平文文字とXORするチェーン暗号。鍵を256通り総当たりして復号する。

## 解析

cts[i]=ct[i]^ct[i-1] (i>=1) なので鍵が分かれば前から順にct[i]=cts[i]^ct[i-1]で復元できる。未知は先頭バイトの鍵(0..255)のみで、既知プレフィックス Alpaca{ で判定できる。

## 解法

for k in range(256): o=[c[0]^k]; for i in range(1,len(c)): o.append(c[i]^o[-1]); rot13して 'Alpaca{' で始まるものを採用。再暗号化して出力と一致を確認。

## 学び・再利用できる手法

- チェーンXORは1バイトの未知数だけなら総当たりで足りる
- 既知プレフィックスで鍵候補を判定する

- **チェーンXORの先頭鍵総当たり**（crypto）: 各バイトが前の平文とXORされる方式は、先頭の鍵1バイトを総当たりし既知プレフィックスで判定する。
  - 適用条件: 鍵空間が小さく、既知のフラグ接頭辞がある

## METISの記録

- 期間: 2026-11-23 19:56 JST 〜 2026-11-23 20:05 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:05 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 382,854 | `b324dec7ba264c3057a6c712eeb82fd8686e1aca01a94d90d685eae2971155c5` |
| 01-00-you-are-my-friend.tar.gz | 534 | `b47f5b4adb5702a5315f6868a3620c9bd9b75435a3d6b5e059315c8256084314` |
| .metis-derived/5850fa2b8e514b28863b2ef7a4dc58a3.bin | 10,240 | `da6b4a87afa44cf6a3cb10162aa7300b899018482421dd83c683da7bc76d7ded` |

<sub>METIS writeup — 更新: 2026-11-23 20:05 JST</sub>
