# Iframe Sandbox

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily B-SIDE remaining |
| 問題番号 | iframe-sandbox |
| カテゴリ | Web |
| 配点 | 1 |
| 状態 | 引き継ぎ待ち |
| Flag | - |
| タグ | iframe, sandbox, postMessage, xss |
| 問題URL | https://alpacahack.com/daily-bside/challenges/iframe-sandbox |
| METIS run | `f5d5969dffd4490280bbc603ba893a81` |

## 概要

脆弱な postMessage origin 検査を利用し、/sandbox を sandbox 属性なしで直接埋め込んで FLAG cookie を読む。サインイン済み instance と外部ホストが必要なため handoff。

## 解析

トップページ経由の入力は sandbox=allow-scripts の opaque origin で実行されるため document.cookie を読めない。しかし /sandbox 自体は静的に直接アクセスでき、response header による sandbox はない。sandbox.html の handler は event.source === window.parent と event.origin.includes(location.hostname) だけを検査する。攻撃者ページが /sandbox を通常の iframe として埋め込み、親 hostname に対象 hostname の文字列を含めれば、注入 script は対象 origin で実行される。配布 Docker では対象 hostname は web なので webhook.site などが substring 検査を通過する。

## 解法

`.metis-state/work/iframe-sandbox-exploit.html` の RECEIVER_URL を置換し、hostname に `web` を含む HTTP(S) origin から配信する。challenge server を起動後、bot の report form にその URL を一度送る。HTML は `http://web:3000/sandbox` を sandbox 属性なしで iframe 化し、load 後に `{type: 'render-html', html: '<script>...document.cookie...</script>'}` を postMessage する。受信した `cookie=FLAG%3DAlpaca%7B...%7D` を decode し、FLAG= の値だけを公式フォームへ一度提出する。外部 HTTPS から内部 HTTP iframe が mixed-content で止まる場合は攻撃 HTML も HTTP 配信する。

## 使用したスクリプト

- [iframe-sandbox-exploit.html](files/iframe-sandb/iframe-sandbox-exploit.html)

## 学び・再利用できる手法

iframe の sandbox 属性だけでなく、保護対象 document への直接アクセス可否と postMessage の完全な origin 比較を確認する。substring による origin 検査は攻撃者 hostname で迂回できる。


## METISの記録

- 期間: 2026-11-29 07:56 JST 〜 2026-11-29 07:56 JST
- 使用アクション数: 3（read_only_artifact_analysis ×3）

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-11-29 08:02 JST | supported | Direct unsandboxed /sandbox embedding bypasses the intended preview sandbox | sandbox.html accepts a parent message when event.origin merely includes location.hostname; an attacker-controlled origin whose hostname contains web can embed /sandbox without a sandbox attribute, inject script, and run same-origin with the FLAG cookie |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 371,847 | `0f51f3c14bf6764c351cc5e24d006be31d1e3990a7ba6a1581251ed15ebecb98` |
| 01-00-iframe-sandbox.tar.gz | 23,546 | `465f517dae7d09b5f107ce8c5ede3b3624f6eb11ec162cac89df1cf9dd602888` |

<sub>METIS writeup — 更新: 2026-11-29 08:03 JST</sub>
