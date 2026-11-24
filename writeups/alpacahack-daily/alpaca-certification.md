# Alpaca Certification

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | alpaca-certification |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:15 JST） |
| Flag | `⟦answer:alpacahack-daily/alpaca-certification.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, https, x509, tls, certificate |
| 問題URL | https://alpacahack.com/daily/challenges/alpaca-certification |
| METIS run | `b78e5a5e3fe04775bc257bb1c4d24a62` |

## 概要

フラグは nginx が提示する自己署名証明書のカスタム拡張 (OID 1.2.3.4.5.6, UTF8String) に埋め込まれている。TLS 接続でサーバ証明書を取得して拡張を読むだけで得られる。

## 解析

openssl.cnf の v3_req にカスタム OID の拡張として値が書かれ、x509_extensions 経由で証明書に入る。証明書は TLS ハンドシェイクで誰にでも公開されるため、証明書拡張に秘密を入れると漏洩する。

## 解法

1) ブラウザの証明書ビューアか openssl s_client -connect HOST:PORT </dev/null | openssl x509 -text で拡張 1.2.3.4.5.6 を読む。2) Python では ssl.get_server_certificate で PEM を取り、DER から正規表現 Alpaca\{[^}]*\} で抽出する。

## 使用したスクリプト

- [alpaca-certification-solver.py](files/alpaca-certi/alpaca-certification-solver.py)

## 学び・再利用できる手法

- 証明書の内容は公開情報であり秘密を入れてはいけない
- 未知 OID の拡張も x509 -text や DER の文字列検索で読める

- **TLS サーバ証明書のカスタム拡張を読む**（web）: ハンドシェイクで提示される証明書を取得し、拡張フィールドや DER 内の文字列から埋め込み値を抽出する。
  - 適用条件: 対象が TLS で自己署名または任意の証明書を提示し、ソースに証明書生成設定がある場合

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:15 JST
- 使用アクション数: 8（official_flag_submission_browser ×1, read_only_artifact_analysis ×7）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:15 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,953 | `70a86eb727056b41bfc3dd8b118404ff8f0f01bf2cd25acb76c006cbbdde192d` |
| 01-00-alpaca-certification.tar.gz | 2,666 | `a70c47e9c6670bca9e72e81bf483ae753698a68342debf2b070854847f29de05` |
| .metis-derived/059558034898480bac1ec23fe47429ec.bin | 20,480 | `88bdc1415dba065e6709cf6b4bc082ce0c3c6fd306633015b2dcb45900164264` |

<sub>METIS writeup — 更新: 2026-11-24 12:15 JST</sub>
