# 読み込んではいけないもの（Web / 20 点）

- 解答者: Claude solver（ctf-web）→ Daybreak 提出
- flag: `⟦answer:writeups/mod-u25-2026/09-must-not-load/writeup.md#1⟧`
- 問題文: statement.md / 配布物: files/ / 当方の成果物: artifacts/（ある場合）

## 解き方
1. `POST /import`（multipart の `xmlfile`）に外部実体を含む XML を送る。`<equipment><name>&x;</name><quantity>1</quantity></equipment>` で `file:///etc/passwd` が結果表に出る → XXE（lxml、resolve_entities=True。SafeFileResolver は通常ファイルに限るだけ）。
2. `/app/app.py` は無く、`/proc/self/cwd/app.py` でソースを取得。`load_service_token()` が `/etc/equipment-system/vault.ini` を読む。
3. vault.ini: key_id=equip-vault-2026、key_file=/opt/equipment-system/keys/master.key、token_file=/opt/equipment-system/secret/service_token.enc。
4. 2 ファイルを XXE で読み、手元で `AESGCM(key).decrypt(blob[:12], blob[12:], b'equip-vault-2026')`。

## おとり・注意
- /flag、/flag.txt、/app/flag.txt 等は存在しない（直接読ませる型ではない）。
- 接続先は web-03（10.0.40.160）。

## 提出
- ⟦answer:writeups/mod-u25-2026/09-must-not-load/writeup.md#1⟧ → correct（10:20 JST）
