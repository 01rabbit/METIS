# stateless-auth

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | stateless-auth |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 15:39 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/stateless-auth.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web |
| 問題URL | https://alpacahack.com/daily/challenges/stateless-auth |
| METIS run | `2c4f63aa375b484991a52b864f6a4063` |

## 概要

HS256 の JWT で sub が admin なら flag を表示する Flask アプリ。JWT の秘密鍵を static/jwt_secret.txt に保存している。

## 解法

Flask は static/ を既定で公開するため、/static/jwt_secret.txt から秘密鍵を取得できた。sub=admin のトークンを自作して /dashboard を開いた。

## 使用したスクリプト

- [forge.py](files/stateless-au/forge.py)
- [get.py](files/stateless-au/get.py)

## 学び・再利用できる手法

- **署名鍵が公開ディレクトリに置かれていないか確かめる**（web）: JWT の秘密鍵をファイルに保存するアプリは、保存先が静的ファイルの公開ディレクトリになっていることがある。鍵が取れれば任意の主体のトークンを作れる。
  - 適用条件: 鍵をファイルに書き出す処理があり、その場所が static などの公開パスの下にある

## METISの記録

- 期間: 2026-12-01 15:16 JST 〜 2026-12-01 15:39 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 15:39 JST | correct | 1 |

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-12-01 15:36 JST | supported | HS256 secret leaked at /static/jwt_secret.txt; forge sub=admin | app.py writes secret to static/, Flask serves static |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,511 | `d8f60dfaac96c057cf67f297521e090955d433e52fa7bf6961a192753278a527` |
| 01-00-stateless-auth.tar.gz | 2,247 | `e51e5d6c644164632437628096596854c49e77697555a47b12081055c921a755` |
| .metis-remote/d9e88d29e90340db9cbabccf5da0eaa4.recv | 464 | `90d0b2c2eb1685e1bc0eeae527d090a83bbca6227452018b148c2aa41cd5b754` |
| .metis-remote/aa68887e714a44e382ab21c61dec6671.recv | 464 | `67e26bf8159b37229872135ebcf11313d51d5dce16be8698bf6816db0cc2b367` |
| .metis-remote/d48a9f189a514deeb9e763615a651e96.recv | 565 | `75172d6c25eb99826de944cc1db584b856eb91c0d2b26442e6344e55d5e0b645` |

### 接続先

- 34.170.146.252:52038

<sub>METIS writeup — 更新: 2026-12-01 15:48 JST</sub>
