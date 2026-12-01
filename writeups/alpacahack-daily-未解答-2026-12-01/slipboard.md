# slipboard

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | slipboard |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 16:00 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/slipboard.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web |
| 問題URL | https://alpacahack.com/daily/challenges/slipboard |
| METIS run | `ab8de396880e4afbbc23da5b8c5031e5` |

## 概要

bot が flag をクリップボードにコピーして入力欄に貼り付け、すぐ消す問題。?q= に反射型 XSS がある。

## 解法

paste イベントで clipboardData を読み、input イベントでも値を拾うスクリプトを注入した。String.replace の特殊パターンを避けるため $ を含めなかった。外部受信先（webhook.site、マスター指定）に貼り付けられた flag が届いた。

## 学び・再利用できる手法

- **すぐ消される貼り付けは paste イベントで捕まえる**（web）: bot が秘密を貼り付けてすぐ消す場合でも、事前に注入したスクリプトの paste イベントで clipboardData を読めば取得できる。input イベントでの取得を予備にする。
  - 適用条件: XSS があり、bot が秘密を入力欄へ貼り付ける操作をする

## METISの記録

- 期間: 2026-12-01 15:15 JST 〜 2026-12-01 16:00 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 16:00 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 395,388 | `6557693bb89881a35a7f904c8f127b0ba29b7af43bd3e430b5b9914026c5f366` |
| 01-00-slipboard.tar.gz | 30,005 | `ae0f67615c0384be9e303cefb24338b7f91d6e58f00d213fbae904e669387392` |
| .metis-remote/3ff76cda77e14c0b8f57c7d59faa8288.recv | 279 | `b5d2afa71435d582dc9996586d6fb0d4c890d75ddd22442c8bdef720a6c45bc8` |

### 接続先

- 34.170.146.252:59185

<sub>METIS writeup — 更新: 2026-12-01 16:03 JST</sub>
