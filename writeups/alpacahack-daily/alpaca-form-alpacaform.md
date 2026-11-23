# AlpacaForm

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | alpaca-form |
| カテゴリ | rev |
| 配点 | 4 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:29 JST） |
| Flag | `⟦answer:alpacahack-daily/alpaca-form-alpacaform.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rev, dotnet, il, xor, winforms |
| 問題URL | https://alpacahack.com/daily/challenges/alpaca-form |
| METIS run | `b5ae9a9ae02944dc9afe7a1901e00a23` |

## 概要

.NET WinForms アプリ (AlpacaForm.dll) の IsValidFlag が長さ 34 と `flag[i] ^ 0x75 == data[i]` を検査する rev 問題。IL を読んで .text 内の静的配列 (file offset 0x2B30, 34 バイト) を特定し、0x75 と XOR して flag を得た。

## 解析

IsValidFlag の IL は (1) 入力長 == 34、(2) 各 i で flag[i] ^ 0x75 と静的配列 data[i] を比較、の構成。配列は RuntimeHelpers.InitializeArray 用のフィールド RVA データとして .text に置かれている。XOR 鍵は定数 1 バイトなので可逆。

## 解法

DLL の file offset 0x2B30 から 34 バイトを読み、各バイトを 0x75 と XOR する。
```python
data=open('AlpacaForm.dll','rb').read()[0x2B30:0x2B30+34]
print(bytes(b^0x75 for b in data))
```
結果が `⟦answer:alpacahack-daily/alpaca-form-alpacaform.md:solution#1⟧` で終わる 34 文字であることを確認した。

## 学び・再利用できる手法

- .NET の静的 byte 配列はフィールド RVA データとして PE 内に生で置かれるので、IL の ldtoken から位置を辿れば dnSpy 等がなくても抽出できる。
- 固定 1 バイト XOR の比較は既知平文 `Alpaca{` で鍵と位置の正しさをすぐ検証できる。

- **.NET IL の静的配列を PE から直接抽出して単一バイト XOR を戻す**（rev）: .NET アセンブリの定数配列は InitializeArray 用のフィールド RVA データとして .text に埋め込まれる。検査メソッドの IL から比較式 (input[i] ^ k == data[i] など) と配列のフィールドを特定し、RVA をファイルオフセットに変換して生バイトを読み、逆演算で正解入力を復元する。
  - 適用条件: .NET アセンブリで検査が単純な可逆演算。デコンパイラがなくても IL と PE ヘッダが読める。

## METISの記録

- 期間: 2026-11-23 09:21 JST 〜 2026-11-23 09:29 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:29 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,416 | `474f6d330dfe017ede9f603bdfceffe28345caa97d6b58fdce4a05fd2218ed57` |
| 01-00-alpaca-form.tar.gz | 79,021 | `15c0e4267dcdb237e4ea7a16b5f0d829b0f3ec6c45c3325a5b520dceed9c6cdb` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
