# Rate My Alpaca

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | rate-my-alpaca |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:11 JST） |
| Flag | `⟦answer:alpacahack-daily/rate-my-alpaca.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, file-upload, php, path-traversal |
| 問題URL | https://alpacahack.com/daily/challenges/rate-my-alpaca |
| METIS run | `bbebbfe6c6ec4f919f4e7f26786a44a7` |

## 概要

PHP 8.1+ の $_FILES['full_path'] をそのままパス結合しているため、../ を含む filename で /var/www/html に任意の PHP を配置でき RCE になる。

## 解析

uploads ディレクトリは php engine off だが、full_path はクライアント指定の相対パスをサニタイズせず保持する。filename に ../html/s.php を指定すると PHP が実行される document root に書き込める。フラグ名は md5 付きなので glob で解決する。

## 解法

multipart で filename="../html/s.php", 内容 <?php foreach(glob('/flag-*.txt') as $f) echo file_get_contents($f); をPOSTし、/s.php にGETするとレスポンスにフラグが返る。

## 使用したスクリプト

- [rate-my-alpaca-solver.py](files/rate-my-alpa/rate-my-alpaca-solver.py)

## 学び・再利用できる手法

- - full_path / filename は信頼できないパス入力
- - 実行禁止ディレクトリでも別ディレクトリへ traversal で回避できる
- - ファイル名が不明でも glob で読む

- **multipart full_path traversal による Web シェル配置**（web）: アップロード名の ../ で実行可能ディレクトリへ書き込む
  - 適用条件: サーバがfull_pathやfilenameをそのままパスに結合する

## METISの記録

- 期間: 2026-11-23 19:57 JST 〜 2026-11-23 20:11 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, read_only_artifact_analysis ×6）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:11 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 389,568 | `da80c65163baea7f2780cf98e256aab3d24a2b556a84b0ffdf77dcab0220bbd7` |
| 01-00-rate-my-alpaca.tar.gz | 1,176 | `9909f1f4fe6f4b4e30e9db4e62f824c406e69bdb02e6c4705d8056e8ce7edaae` |
| .metis-derived/bf00ea4cdc404ac4aa5defb9cb27b780.bin | 10,240 | `f57bfd3621bf5286cfe89265dd59472a7603a8f71db2c45fd92cb1f51a51245b` |

<sub>METIS writeup — 更新: 2026-11-23 20:11 JST</sub>
