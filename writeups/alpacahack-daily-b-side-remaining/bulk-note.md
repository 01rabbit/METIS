# Bulk Note

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily B-SIDE remaining |
| 問題番号 | bulk-note |
| カテゴリ | Web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 07:49 JST） |
| Flag | `⟦answer:alpacahack-daily-b-side-remaining/bulk-note.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, yaml, alias, shared-reference, mutation |
| 問題URL | https://alpacahack.com/daily-bside/challenges/bulk-note |
| METIS run | `5aa99b8254c845acb5d2ddda10005eca` |

## 概要

YAMLアンカーとエイリアスで同じ可変オブジェクトをbulk配列内に2回配置し、hidden noteのFLAG置換後にsessionIdを復元して読み出す問題。

## 解析

js-yamlのloadはアンカー参照をコピーではなく同一JavaScriptオブジェクトとして復元する。サーバーのcreateハンドラはdocを直接変更し、hiddenの場合はcontentをFLAGへ置換してsessionIdとisHiddenを削除する。したがって同一docを配列の次要素でも再処理すると、FLAGになったcontentを保持したままsessionIdが再設定され、getの認可条件を満たせる。

## 解法

次のYAMLをPOSTする。

```yaml
- &x
  command: create
  content: x
  isHidden: true
- *x
```

1件目が共有オブジェクトのcontentをFLAGに置換し、2件目が同じオブジェクトにsessionIdを戻す。レスポンスの2件目のIDを使い、次をPOSTする。

```yaml
- command: get
  id: <2件目のID>
```

公式インスタンスで隠しノートを取得し、公式ブラウザフォームへ提出したところSolved表示になった。

## 学び・再利用できる手法

YAMLエイリアスを受理するbulk APIでは、各要素が独立オブジェクトだと仮定せず、ハンドラのin-place mutationが後続要素や保存済み参照へ伝播するか確認する。


## METISの記録

- 期間: 2026-11-29 07:47 JST 〜 2026-11-29 07:49 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 07:49 JST | correct | 1 |

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-11-29 07:49 JST | supported | YAML alias reuses one mutable object across bulk command elements | Two create commands referencing one YAML anchor returned two IDs; a subsequent get of the second ID returned the hidden note, and the official page displayed Solved |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 370,315 | `afa859ba9f1778f62edfea8229c101aa0e07c24b097f551afc07e0869b96fb3a` |
| 01-00-bulk-note.tar.gz | 10,597 | `389dfeb2732e98174ce749bce1e199e455b8e4c175e56fac1ead2f0e8d328acd` |

<sub>METIS writeup — 更新: 2026-11-29 07:50 JST</sub>
