# flag obfuscation

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | flag-obfuscation |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:05 JST） |
| Flag | `⟦answer:alpacahack-daily/flag-obfuscation.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rev, obfuscation, ipv6, pe |
| 問題URL | https://alpacahack.com/daily/challenges/flag-obfuscation |
| METIS run | `e0760e9ae42743739917464fc590e067` |

## 概要

配布された data.h は PE 実行ファイルを 16 バイトずつ IPv6 文字列に変換した配列。逆変換で PE を復元し、main の即値からフラグ文字列を読み取った。

## 解析

obfuscator.c は inet_ntop(AF_INET6) でバイナリを 16B チャンクごとにテキスト化するだけの可逆変換。ipaddress.IPv6Address(x).packed で完全に元へ戻る。復元した Windows PE (MinGW) の main は、期待フラグを 8 バイトの mov 即値としてスタックに積み strncmp で比較する。

## 解法

1) data.h の各行を正規表現で抽出 2) ipaddress.IPv6Address(s).packed を連結して .exe を復元 3) strings / xxd で main 付近 (mov rax, imm64 の連続) からフラグ断片を連結。実行せず静的に確認。

## 学び・再利用できる手法

- バイナリのテキスト化 (IPv6/MAC/UUID) は packed 変換で即復元できる
- MinGW の比較文字列は imm64 の mov 列として strings に断片で現れる

- **IPv6 文字列配列から元バイナリを復元**（rev）: inet_ntop で 16B ごとに文字列化された配列を ipaddress の packed で連結して元ファイルに戻す。
  - 適用条件: 難読化が可逆な固定長エンコードであること。
- **imm64 の mov 列から埋め込み文字列を回収**（rev）: コンパイラが短い定数文字列を mov imm64 で積むため、strings の断片とスタックオフセットの連続性から全体を復元する。
  - 適用条件: 比較対象が定数としてコードに埋め込まれていること。

## METISの記録

- 期間: 2026-11-23 19:56 JST 〜 2026-11-23 20:05 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, read_only_artifact_analysis ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:05 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 382,113 | `966e577cc09befc323fb338423233e47b688e57ae80af37b9af15bfe63f3eb49` |
| 01-00-flag-obfuscation.tar.gz | 28,458 | `b57d2a7e1282383b9d08c67dbd8a058297956a5008572a38cee5eb48ea8bef83` |

<sub>METIS writeup — 更新: 2026-11-23 20:05 JST</sub>
