# Flag for Switch

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | flag-for-switch |
| カテゴリ | web |
| 配点 | 1.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:53 JST） |
| Flag | `⟦answer:alpacahack-daily/flag-for-switch.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, user-agent, header-spoofing, express |
| 問題URL | https://alpacahack.com/daily/challenges/flag-for-switch |
| METIS run | `4274d36b59ca43d58d1e4a28b3afaab6` |

## 概要

Express アプリが User-Agent に "Switch" が含まれる場合だけ flag 入りの HTML を返す。User-Agent ヘッダを偽装して GET / するだけで解ける。

## 解析

index.js の唯一のルート GET / が userAgent.includes("Switch") を判定し、真なら FLAG 環境変数を埋め込んだ HTML を返す。認証やその他の検査はない。User-Agent はクライアントが自由に設定できる。

## 解法

User-Agent: Mozilla/5.0 (Nintendo Switch) を付けて GET / を送り、レスポンスの h1 から flag を読む。

```
curl -H 'User-Agent: Mozilla/5.0 (Nintendo Switch)' BASE/
```

## 学び・再利用できる手法

- User-Agent によるアクセス制御はクライアント側で任意に偽装できる。

- **User-Agent 判定によるコンテンツ制御のヘッダ偽装回避**（web）: サーバが User-Agent の部分一致で表示内容を切り替える場合、該当文字列を含む User-Agent ヘッダを送れば制限付きコンテンツを取得できる。
  - 適用条件: アクセス制御やコンテンツ出し分けが User-Agent などクライアント申告ヘッダのみに依存していること。

## METISの記録

- 期間: 2026-11-23 09:20 JST 〜 2026-11-23 09:53 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×6, scoped_web_requests ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:53 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,031 | `d0f67cca9630a859dcf0ae1a4306e9b8d1c9c45b8fba4618a61816f029d17037` |
| 01-00-flag-for-switch.tar.gz | 8,250 | `59ab977ac774a0333e4759cd3dfe019adb6a80e92a9c9ee97831992dbe83d0c0` |
| .metis-derived/61af2755dfd4472188e277e9a2f4f438.bin | 40,960 | `d94205da51d9c9ac259839e5283da6f7adf3faff55df4910074a8f588c4f5586` |
| .metis-web/bf1630616c1e402e8f5a6bb04f31b477.bin | 179 | `c0c04a4f839ced00b84f58cecd8613974b34d875b3be07646cf9c29f56b8341c` |
| .metis-web/bba4fad93f904c3699baee4ec7285382.bin | 179 | `c0c04a4f839ced00b84f58cecd8613974b34d875b3be07646cf9c29f56b8341c` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
