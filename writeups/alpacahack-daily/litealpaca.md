# LiteAlpaca

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | litealpaca |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:05 JST） |
| Flag | `⟦answer:alpacahack-daily/litealpaca.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | supply-chain, pypi, pth, base64, offline |
| 問題URL | https://alpacahack.com/daily/challenges/litealpaca |
| METIS run | `23ba7bdef1e04e88b102b242a99eed14` |

## 概要

PyPI配布のwheelに混入した.pthファイルを調べ、Python起動時に自動実行されるbase64埋め込みペイロードを復号する問題です。サーバー接続は不要で、オフライン解析で完結します。

## 解析

wheel内のlitealpaca_init.pthは、site処理で自動実行される .pth の仕様を悪用し、subprocess.Popenで子プロセスを起動して base64 で隠したコードを exec しています。埋め込みペイロードは単なる文字列なので、実行せず復号するだけで中身を確認できます。

## 解法

1) tar.gzを展開し、extracted-wheel配下の *_init.pth を読む。2) pth内の b64decode('...') の文字列を正規表現で取り出して復号する。3) 復号結果の echo '...' から文字列を取り出す。pthは実行せず、復号のみで足ります。コード例: re.search(r"b64decode\('([A-Za-z0-9+/=]+)'\)", text) -> base64.b64decode -> re.search(r"echo '([^']+)'", payload)

## 使用したスクリプト

- [litealpaca-solver.py](files/litealpaca/litealpaca-solver.py)

## 学び・再利用できる手法

- .pthファイルはPython起動時に実行されるため、依存パッケージの供給網検査では最初に確認する
- base64で隠された処理は復号だけで内容を確認でき、実行は不要

- **pthファイルによる起動時コード実行の検出**（misc）: site処理で実行される .pth の import 行を確認し、埋め込みペイロードを復号して挙動を特定する
  - 適用条件: wheelやsite-packagesに.pthが含まれる場合
- **base64埋め込みペイロードの静的復号**（misc）: exec(b64decode(...)) 形式の文字列を実行せずに抽出・復号して平文の処理を読む
  - 適用条件: ペイロードが文字列リテラルとして埋め込まれている場合

## METISの記録

- 期間: 2026-11-23 19:56 JST 〜 2026-11-23 20:05 JST
- 使用アクション数: 10（official_flag_submission_browser ×1, read_only_artifact_analysis ×9）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:05 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 382,285 | `48dfbb8d936a8fee9cbe63f59cc4c05c67636d81213f817274061a9c15340467` |
| 01-00-litealpaca.tar.gz | 1,936 | `c2b29bdc1945233d7c1afea4a004f508c49b3a97ca97f0bcf63a97d259fc7400` |
| .metis-derived/074dd79cf16740398dc4c9ebe6bc05fb.bin | 20,480 | `0a14a9909be75b1a5e936f29707b3fcea766766abe17deb5e073b4cce86dd582` |

<sub>METIS writeup — 更新: 2026-11-23 20:05 JST</sub>
