# Lucky Redirect

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | lucky-redirect |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:44 JST） |
| Flag | `⟦answer:alpacahack-daily/lucky-redirect.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, flask, redirect, oracle |
| 問題URL | https://alpacahack.com/daily/challenges/lucky-redirect |
| METIS run | `f3fc1bdce5a44504b4f4bcaa4c2f5d21` |

## 概要

フラグ文字列の各接頭辞が /A/l/p/... のルートになっており、当たりの時だけ次の文字のルートへ redirect する。Location ヘッダが次の1文字を漏らすため、リトライだけでフラグを復元できる。

## 解析

各ルートは 1/5 の確率で次ルート(flag_{i+1})へ redirect し、外れは /nope へ redirect。url_for が次の接頭辞パスを生成するため Location が次の文字を直接開示する。確率的なゲートはブルートフォース耐性にならず、リトライで突破できる。

## 解法

/A から開始し、リダイレクトを追従せず GET を繰り返す。Location が /nope 以外ならそのパスへ進む。最終ルートが当たるとレスポンス本文にフラグが出る。パスを URL デコードすれば途中でも文字が読める。

## 使用したスクリプト

- [lucky-redirect-solver.py](files/lucky-redire/lucky-redirect-solver.py)

## 学び・再利用できる手法

- 確率的ゲートはリトライで突破できる
- Location ヘッダ経由の情報漏えいに注意
- redirect は自動追従せず手動で観察する

- **Redirect Location を oracle にした逐次復元**（web）: redirect を追従せず Location を読み、当たり/外れで分岐するルートを retry で辿る
  - 適用条件: 秘密が URL ルートに埋め込まれ、確率的判定で redirect する

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:44 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×5）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:44 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,925 | `57ceef1a2e0574ae220aa5b5b9798427a61050ba26d57c0bdbb1a1f4edb6b213` |
| 01-00-lucky-redirect.tar.gz | 990 | `bd28b5dad61000644c3c5be7ca731ea89d5f01122e96abc22aab95dc7dd68518` |
| .metis-derived/8291d8ff530545c2988182067ef5caab.bin | 10,240 | `68c98eb698fdd4a4fc004d8c953b441343a18174243542805d73e28e98f97470` |

<sub>METIS writeup — 更新: 2026-11-24 00:44 JST</sub>
