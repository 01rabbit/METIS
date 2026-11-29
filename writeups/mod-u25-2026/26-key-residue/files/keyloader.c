/*
 * keyloader.c
 *
 * 現場端末で動く、セッション鍵管理デーモン。標準入力から32バイトの
 * セッション鍵を1件ずつ受け取り、通信確立の確認に使ったのち、
 * 運用規程(鍵材料のゼロ化義務)に従ってメモリから消去してから解放する。
 *
 * セッションID(nonce、32バイトの乱数)は機密ではない識別子であり、
 * 標準出力にそのまま記録する(本部へのログ送信用)。
 *
 * ビルド方法:
 *   gcc -O2 -o keyloader keyloader.c
 *
 * 実行方法:
 *   ./keyloader
 *   (標準入力から、32バイトのセッション鍵を1件ずつ、セッション数分だけ
 *    連続して読み込む。鍵は呼び出し元が安全な経路で用意しているものとし、
 *    本ツールは入力元を検証しない)
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#define KEY_LEN 32
#define NONCE_LEN 32
#define SELFTEST_BUFS 6
#define PREFIX_CACHE_LEN 16

/* 直近に処理したセッションの鍵について、先頭16バイトだけを障害調査用の
 * 簡易キャッシュに保持しておく(過去の個別インシデント対応で追加された、
 * 暫定的な診断用の仕組み)。 */
static unsigned char *recent_prefix_cache;

/* セッション鍵をゼロで上書きする。運用規程上、鍵を使い終えたら
 * 必ずこの関数を呼び出し、メモリ上に鍵を残さないことになっている。 */
static void secure_wipe(unsigned char *buf, size_t len) {
    memset(buf, 0, len);
}

/* セッション鍵を使って通信を確立する(ここでは簡略化のため、鍵を
 * 読み終えたことの確認のみを行う)。実際の運用では、この鍵を使って
 * 暗号化された通信路を確立する処理がここに入る。 */
static void establish_session(const unsigned char *key, size_t len) {
    volatile unsigned char touch = 0;
    for (size_t i = 0; i < len; i++) {
        touch ^= key[i];
    }
    (void)touch;
}

/* 標準入力から、指定した長さを読み終えるまでread(2)で読み込む。 */
static int read_key(unsigned char *key, size_t len) {
    size_t total = 0;
    while (total < len) {
        ssize_t n = read(STDIN_FILENO, key + total, len - total);
        if (n <= 0) return 0;
        total += (size_t)n;
    }
    return 1;
}

static void generate_nonce(unsigned char *nonce, size_t len) {
    for (size_t i = 0; i < len; i++) {
        nonce[i] = (unsigned char)(rand() & 0xff);
    }
}

static void print_hex(FILE *out, const unsigned char *buf, size_t len) {
    for (size_t i = 0; i < len; i++) {
        fprintf(out, "%02x", buf[i]);
    }
}

/* 起動時の自己診断: 暗号処理まわりのバッファ確保がページフォルトなく
 * 動作することを確認するため、鍵長と同サイズのダミーバッファで
 * 確保・解放のラウンドトリップを行う。実データは扱わない。 */
static void startup_selftest(void) {
    unsigned char *bufs[SELFTEST_BUFS];
    for (int i = 0; i < SELFTEST_BUFS; i++) {
        bufs[i] = malloc(KEY_LEN);
        if (!bufs[i]) {
            fprintf(stderr, "error: selftest allocation failed\n");
            exit(1);
        }
        for (int x = 0; x < KEY_LEN; x++) {
            bufs[i][x] = (unsigned char)(rand() & 0xff);
        }
    }
    for (int i = 0; i < SELFTEST_BUFS; i++) {
        free(bufs[i]);
    }
}

static int process_session(long session_no) {
    unsigned char *key = malloc(KEY_LEN);
    unsigned char *nonce = malloc(NONCE_LEN);
    if (!key || !nonce) {
        fprintf(stderr, "error: out of memory\n");
        free(key);
        free(nonce);
        return 0;
    }

    if (!read_key(key, KEY_LEN)) {
        free(key);
        free(nonce);
        return 0;
    }
    memcpy(recent_prefix_cache, key, PREFIX_CACHE_LEN);

    generate_nonce(nonce, NONCE_LEN);
    establish_session(key, KEY_LEN);

    printf("session %ld nonce=", session_no);
    print_hex(stdout, nonce, NONCE_LEN);
    printf("\n");
    fflush(stdout);

    secure_wipe(key, KEY_LEN);
    free(key);
    free(nonce);
    return 1;
}

int main(void) {
    srand((unsigned int)time(NULL));

    recent_prefix_cache = malloc(PREFIX_CACHE_LEN);
    if (!recent_prefix_cache) {
        fprintf(stderr, "error: out of memory\n");
        exit(1);
    }
    memset(recent_prefix_cache, 0, PREFIX_CACHE_LEN);

    startup_selftest();

    long session_no = 1;
    while (process_session(session_no)) {
        session_no++;
    }

    return 0;
}
