# animal-viewer

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | animal-viewer |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 15:56 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/animal-viewer.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web |
| 問題URL | https://alpacahack.com/daily/challenges/animal-viewer |
| METIS run | `70f7f49577a44640be31d459122b7a40` |

## 概要

?animal= の値が < と > だけ除かれて <img src="/[ANIMAL].png"> に入る属性注入の問題。

## 解法

" で属性を抜けて onerror を加えた。最初はページ側が付け足す .png が document.cookie.png となって undefined が届いたため、末尾を // で注釈にして再送し、外部受信先（webhook.site、マスター指定）で flag を得た。

## 学び・再利用できる手法

- **注入の後ろに固定文字列が付くときは // で JS の注釈にする**（web）: イベントハンドラに注入した JS の直後にページ側の固定文字列（.png など）が続くと、式の一部として評価されて結果が壊れる。末尾を // にすれば残りは注釈になる。
  - 適用条件: 属性値の途中に入力が入り、その後ろに固定の拡張子や文字列が連結される

## METISの記録

- 期間: 2026-12-01 15:14 JST 〜 2026-12-01 15:56 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 15:56 JST | correct | 1 |

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-12-01 15:37 JST | proposed | Reflected attribute injection: animal is put unescaped into img src; only <> blocked, so quote breaks out and onerror runs JS reading non-HttpOnly FLAG cookie | web/index.js lines: html.replace('[ANIMAL]',animal), filter only < >; bot/bot.js sets FLAG cookie path / domain animal-viewer, no httpOnly; read only, not run |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 395,024 | `fe7fcb7fd3079ee0bdbc7dcd0c8109da409620608d8f0bafbf3683a17bdc9e8b` |
| 01-00-animal-viewer.tar.gz | 1,038,944 | `23dd8d66447f3accb5e3927da4ffe64078a73cf5e46f9cff620c8ac712eddf0b` |
| .metis-remote/4796466fd3f540baa8c2918bd4675351.recv | 280 | `e43f035217a96aa14b2410006503d516408487023c157f4e1fe750abdbb5aa2e` |
| .metis-remote/f0aca56d2ef04ee5bf3b743e661fb6ce.recv | 280 | `2bf298c628b347a24ebc913f85943a7f1e14596fccc27dcf857e19e8e59af011` |

### 接続先

- 34.170.146.252:58804

<sub>METIS writeup — 更新: 2026-12-01 16:03 JST</sub>
