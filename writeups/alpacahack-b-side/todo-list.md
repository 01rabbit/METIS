# TODO List

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | todo-list |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/todo-list.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | xss, dompurify, truncation, cookie-path |
| 問題URL | https://alpacahack.com/daily-bside/challenges/todo-list |
| METIS run | `5ba9e91915b24a778e768ab674242cc6` |

## 概要

DOMPurify で無害化した後に .slice(0, 255) で切り詰めている。属性の途中で切れるように長さを調整し、次の TODO の文字列を属性として解釈させる。

## 解法

先に onerror 用の本体 B（引用符で始まり < > を含まない）を登録し、次に 'a'×237 + <img src=x alt=""> を登録した。無害化後の 257 文字が 255 で切れて alt=" が開いたままになり、B の先頭の " で閉じて onerror が有効になった。onerror は sessionId の Cookie を path=/todos で上書きし、document.cookie（FLAG を含む）を自分のリストへ POST する。bot に ?sessionId=SID を報告して回収した。

## 学び・再利用できる手法

- **無害化の後の切り詰めで属性を閉じさせない**（web）: サニタイズ後に長さで切ると、閉じていない属性やタグが残る。隣接する別の出力の文字列が属性値の続きとして解釈され、イベントハンドラを注入できる。
  - 適用条件: サニタイズ後に slice などで切り詰め、複数の出力が同じページに並ぶ
- **path 付き Cookie で bot のリクエストを自分のセッションに向ける**（web）: より長い path の Cookie は同名の Cookie より先に送られる。httpOnly の Cookie があっても、path=/todos の Cookie を JS で設定すれば bot の POST を自分のセッションに記録させられる。
  - 適用条件: bot の閲覧ページで JS が動き、書き込み先がセッション Cookie で決まる

## 参考

- https://alpacahack.com/daily-bside/challenges/todo-list

## METISの記録

- 期間: 2026-11-29 08:57 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, scoped_web_requests ×7）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 376,980 | `8d94dd4d40ecc7d05c16721dd24b8a44648a07eb12c03121c09b2a35a60a6345` |
| 01-00-todo-list.tar.gz | 36,670 | `e4c9951425f9f203dc2a607cd7667176637ca7657117e5ac57c036dbb66de146` |
| .metis-web/0e105725ff474656972f77931901b516.bin | 2,295 | `c15363fa77263ece944141c0c4563d253a37ed8d3e0217d8817bd0dccc2b4d7e` |
| .metis-web/2479d788746a4806a54f4611d5f144d3.bin | 23 | `4a420424a2c575891b5947fe46615eb7968fc4e8d212361d6a631dc01407558b` |
| .metis-web/0308187d4b1f49a690b4a64698f7ff37.bin | 23 | `4a420424a2c575891b5947fe46615eb7968fc4e8d212361d6a631dc01407558b` |
| .metis-web/ce0fa0fe05a54356866fdf14711b4c62.bin | 2,846 | `0d8f0c4c9efedac0e46b331ea93bfb55d03e67c60d218aae180fd49de64e01d9` |
| .metis-web/dc199a35d9fb47818bd8ed47d7407e56.bin | 2,846 | `0d8f0c4c9efedac0e46b331ea93bfb55d03e67c60d218aae180fd49de64e01d9` |
| .metis-web/19c9ebb3f9184106a94c55562636bce6.bin | 2 | `565339bc4d33d72817b583024112eb7f5cdf3e5eef0252d6ec1b9c9a94e12bb3` |
| .metis-web/dcda5511e0994550a01ad23194c376d5.bin | 2,928 | `25764b651c8a44aeacd5280993ee794af04a1f21ea59fef271e323574c153a90` |

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
