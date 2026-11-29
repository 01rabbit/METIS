機密文書閲覧ゲートウェイ

同梱の server.py は、コンテスト環境で稼働しているサービスと同一のソースである。

接続先:
    nc <HOST> <PORT>
    (HOST / PORT は CTFd の問題ページに表示される接続情報に従うこと)

プロトコル:
    行単位のテキストプロトコルである。接続するとバナーが表示される。
    主なコマンド(詳細は接続後に HELP で確認できる):
      START                              セッションを開始する。
      STATUS <token>                     必要な二名・承認状況を表示する。
      CHALLENGE <token> <approver>       決裁者への承認鍵を取得する。
      REQUEST <token> <approver> <nonce> 承認を申請する。
      OPEN <token>                       機密文書を開く。

目的:
    機密文書を開き、flag を入手せよ。

flag 形式:
    FLAG{...}
