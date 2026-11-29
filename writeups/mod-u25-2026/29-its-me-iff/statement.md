# おれだよオレオレ (Crypto, 30)

演習空域で行う対抗演習の評価として、架空国の哨戒機役を務める機体に搭載された敵味方識別(IFF)応答機について、認証方式の強度を検証する許可を受けている。応答機は質問信号を受けると、検証完了パルスと署名フレームの2つを返す。質問をこちらから送り、応答のタイミングを約2.8時間にわたり記録した。同時刻の自軍レーダー航跡も手元にある。

記録を解析し、応答機のECDSA署名の秘密鍵 dを復元できるかを検証せよ。鍵を復元できれば、第三者がこの応答機になりすまして「味方」と応答できることを示せる。transponder_spec.txt の記載に従い、復元した d と、作り直した命令認証タグから鍵を導き、暗号化されたFlag「 flag.enc」 を復号せよ。検証の対象は配布ファイルに限られる。


配布ファイル:  **dist.zip(8ファイル)**
* intercept.jsonl
* track.jsonl
* pubkey.pem
* receiver_spec.txt
* transponder_spec.txt
* patrol_memo.txt
* auth_capture.pcap
* flag.enc


解答形式:  FLAG{...}(中括弧内は英小文字・数字・アンダースコア。

例: ⟦answer:writeups/mod-u25-2026/29-its-me-iff/statement.md#1⟧)である。


【本問題はフィクションである】登場する組織・人物・事案はすべて教育目的で作成した架空の設定であり、実在の組織や事案とは関係がない。

connection_info: None
