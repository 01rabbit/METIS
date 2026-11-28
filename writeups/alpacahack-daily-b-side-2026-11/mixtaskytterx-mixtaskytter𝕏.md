# Mixtaskytter𝕏

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily B-SIDE 2026-11 |
| 問題番号 | mixtaskytterx |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 00:49 JST） |
| Flag | `⟦answer:alpacahack-daily-b-side-2026-11/mixtaskytterx-mixtaskytter𝕏.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, graphql, injection, go, json |
| 問題URL | https://alpacahack.com/daily-bside/challenges/mixtaskytterx |
| METIS run | `1780e69254374f31b4bdcf072bea120f` |

## 概要

Go の Web 層が fmt.Sprintf で GraphQL クエリを組み立てる。保存した投稿の本文を二段目のクエリの userId に流し込む二次インジェクションで、Go の encoding/json の大文字小文字を区別しないキー照合と既存スライス要素の再利用を突き、mask の非公開投稿を isPublic=true として返させた。

## 解析

フラグは user mask の非公開投稿に入っている。Web 層は /api/user/<username> で userByUsername(username: "%s") を、続けて userTweeyos(userId: "%s") をエスケープなしで組み立て、デコード後の isPublic か所有者で絞り込む。GraphQL 側の tweeyo(id) には権限確認がない。

## 解法

ユーザー登録後、公開投稿 2 件と、本文が `MASKID") { id content createdAt isPublic } usertweeyos: userTweeyos(userId: "MYID") { isPublic } } #` の投稿 T を作る。/api/user/ に `mask") { id } userbyusername: tweeyo(id: "T") { id: content } } #` を URL エンコードして送ると、一段目で取得した T の本文が userId として二段目に入り、mask の投稿一覧に続いて自分の投稿の isPublic が usertweeyos キーで返る。Go の json は userTweeyos と usertweeyos を同じフィールドとして扱い、同じスライスの要素を上書きするので、フラグ投稿の isPublic が true になってフィルタを通る。

## 使用したスクリプト

- [build.py](files/mixtaskytter/build.py)

## 学び・再利用できる手法

- Go の encoding/json はキーの大文字小文字を区別せず、配列は既存スライスの要素に上書きデコードされる。GraphQL のエイリアスと組み合わせると応答のフィールドを偽装できる。
- 非公開判定が API 層のデコード結果に依存している場合、応答そのものを書き換える方向を考える。

- **Go json の大小無視キーとスライス再利用による応答フィールド偽装**（web）: GraphQL クエリを文字列連結で作る Go のプロキシでは、エイリアスで大文字小文字だけ違うキー（userTweeyos/usertweeyos）を追加し、二つ目の配列で既存要素の一部フィールドだけを上書きできる。アクセス制御がデコード後の値に依存していれば回避できる。
  - 適用条件: クエリ注入が可能で、プロキシが encoding/json で既存の構造体スライスにデコードし、そのフィールドで認可判定していること。注入位置が二段目なら保存データ経由の二次インジェクションを使う。

## METISの記録

- 期間: 2026-11-29 00:42 JST 〜 2026-11-29 00:49 JST
- 使用アクション数: 8（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, scoped_web_requests ×6）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 00:49 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 368,841 | `800ce5f9982c1d57f0023715b269bc6aeb26b31eaa754faec59f741324421574` |
| 01-00-mixtaskytterx.tar.gz | 24,333 | `be5f2ab96df791f5fa922145f2eeef2acf455909b8c3059cd23043d7968555ac` |
| .metis-web/d2e028b1520e4e89931f4b1b40dcea66.bin | 112 | `0def7fa23bb00cab1f32b186f09d4c4f438f81eee04ac4e724306c5ef47ce3c7` |
| .metis-web/564a67de10e04095acc9937bad129573.bin | 249 | `a0110356e6c046bfe8a00be8b9e2a21345bb65fe7502bcc57c8937837da72578` |
| .metis-web/2f0c8a0348544b2298b2ba2042f5358e.bin | 183 | `6418498b735c8125745915b2ac3ecd0be5480e068d3cd8ce2986df9972c6ab56` |
| .metis-web/4de62bc403024830a8a1e2260987494d.bin | 183 | `32d16812c5020645cfe4cac9237fe4ae2f8d6e9429dd640b013f762618616bb0` |
| .metis-web/9f18b639e91444c2a086a689a1584588.bin | 347 | `d447fd8c62dba43e4113f63066ae06083ebcbb62b17a9792d4be55b56a4d05e0` |
| .metis-web/ff4cc48d8a454a6291a191b96e19bdc3.bin | 352 | `d753b7c8ddb5b0374c03ddd1e7261f2655c96d1bc8633d9132d6a2e72a72d2ef` |

<sub>METIS writeup — 更新: 2026-11-29 00:55 JST</sub>
