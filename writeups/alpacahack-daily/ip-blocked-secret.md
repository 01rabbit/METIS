# IP Blocked Secret

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | ip-blocked-secret |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:44 JST） |
| Flag | `⟦answer:alpacahack-daily/ip-blocked-secret.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | sqli, regex, x-forwarded-for, sqlite |
| 問題URL | https://alpacahack.com/daily/challenges/ip-blocked-secret |
| METIS run | `29a9937096da45c4b961c872f52c5e9f` |

## 概要

IPv4 検証の正規表現で '.' をエスケープしていないため、X-Forwarded-For の3箇所に任意文字(クォート含む)を入れられ、INSERT 文への SQL injection が成立する。secret 側は引用符がエスケープされるが、ip 末尾の ' で文字列が閉じ、secret が SQL として解釈される。

## 解析

IPV4_RE は \d{,3}.\d{,3}.\d{,3}.\d{,3} で '.' が任意文字、桁は空も可。ip='11'' は検証を通り、INSERT の '{ip}', '{secret}' で '' エスケープとなり文字列が secret 直前で閉じる。以後 secret は引用符なしの生 SQL になる。保存される ip は "11', "+式 になる。

## 解法

1) XFF="11'" で POST /set secret="||1,(select flag from flag))--"。ip 列は "11', 1"、secret 列は flag になる。2) 同じ cookie で XFF="11', 1" (正規表現を満たす) として GET / すると ip 一致で secret(=flag) が表示される。

## 使用したスクリプト

- [ip-blocked-secret-solver.py](files/ip-blocked-s/ip-blocked-secret-solver.py)

## 学び・再利用できる手法

- 正規表現の未エスケープ '.' を見逃さない
- クォート二重化だけでは隣接フィールド経由の注入を防げない
- 保存値が後段の ip 照合に使われる点も満たす必要がある

- **未エスケープ '.' の IP 正規表現経由の SQLi**（web）: fullmatch の IP 検証で '.' が任意文字なので、ヘッダ値に引用符を混ぜて SQL を壊せる。末尾の ' と次フィールドの開き引用符で文字列を閉じ、後続フィールドを生 SQL 化する。
  - 適用条件: ヘッダ値が文字列連結で SQL に入り、検証が緩い正規表現であること。
- **RETURNING 付き INSERT で副問い合わせを別列へ保存し表示**（web）: INSERT の値に (select ...) を入れ、後で表示される列に秘密値を保存して読み出す。後段の照合条件(ip一致)も注入結果が検証を通るよう設計する。
  - 適用条件: 保存値が後で画面に出ること。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:44 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, scoped_web_requests ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:44 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,390 | `8231777f751d0997808a7302a91a7c8aa24577226b04082d99f874d9bf3739b1` |
| 01-00-ip-blocked-secret.tar.gz | 1,947 | `25009ec40360088a98c2657d3932293d537286aaa1ba96fa329402a01dc1bc27` |
| .metis-derived/805336a5d4b446928df3863100a1349e.bin | 10,240 | `0b7cb5ea11444e30f6b507a0bc02df21a499cb0cefc8114bfe60fd80ee43294b` |
| .metis-web/b5e94658c0964c1d93fb0fc50492feda.bin | 189 | `9cd515fe301e7cace88e57e496565c1a145bfe0f883e29a03877d05789d6546c` |
| .metis-web/419319508d7945c084bae89e1ec1dd8a.bin | 373 | `40a32099a3ae199589c85f5e1815fb845975354749224a44ca335fe917178830` |

<sub>METIS writeup — 更新: 2026-11-24 00:44 JST</sub>
