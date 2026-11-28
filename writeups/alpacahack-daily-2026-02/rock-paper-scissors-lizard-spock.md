# Rock Paper Scissors Lizard Spock

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | rock-paper-scissors-lizard-spock |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:41 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/rock-paper-scissors-lizard-spock.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | cookie-replay |
| 問題URL | https://alpacahack.com/daily/challenges/rock-paper-scissors-lizard-spock |
| METIS run | `9c62e1631667498aaf562c55798c4ffe` |

## 概要

連勝数が署名付き Cookie だけに保存されるため、負けたら直前の勝ちの Cookie を送り直せば連勝が途切れない。

## 解法

勝ったときだけ Cookie を保存し、負けや引き分けの後は保存した Cookie で再挑戦した。約 230 回で 100 連勝に達し、トップページにフラグが出た。

## 学び・再利用できる手法

- **サーバーに状態のない署名付き Cookie を再送して進行を巻き戻す**（web）: 署名は改ざんを防ぐが、古い正当な値の再送は防がない。進行状態を Cookie だけに持つと巻き戻せる。
  - 適用条件: 連勝数などの進行状態が署名付き Cookie にあり、サーバー側の記録がない

## 参考

- https://alpacahack.com/daily/challenges/rock-paper-scissors-lizard-spock

## METISの記録

- 期間: 2026-11-29 00:47 JST 〜 2026-11-29 01:41 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:41 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 391,725 | `58e7e76bc4e3089b9e63941c50e8bc743cb05db50cb6fee223d6878847d6fcd0` |
| 01-00-rock-paper-scissors-lizard-spock.tar. | 9,155 | `08f8ec2530f653825a1a06849c36c1ed20d239544f734c248a95cb18821060cd` |
| .metis-remote/607909af1410401f819d5d1e40b471ad.recv | 96,766 | `8095a94f01b6548d299ec94356f3cfcfaf5502713bfcd4ccc09e674e48067ec5` |

### 接続先

- 34.170.146.252:58251

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
