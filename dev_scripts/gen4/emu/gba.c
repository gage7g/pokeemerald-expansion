// Headless test runner on libmgba: ./gba rom.gba script.txt outdir save.sav   (symbols: syms.txt next to the ROM)
// build: gcc -O2 -o gba gba.c -lmgba -lpng
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <stdarg.h>
#include <fcntl.h>
#include <png.h>
#include <mgba/core/core.h>
#include <mgba/core/log.h>
#include <mgba/core/serialize.h>
#include <mgba/core/blip_buf.h>
#include <mgba-util/vfs.h>
static struct mCore *c; static color_t *vb; static unsigned W, H; static const char *out; static long frames, logs;
static struct { char n[72]; uint32_t a; } *sy; static int ns;
static void lg(struct mLogger *l, int cat, enum mLogLevel lv, const char *f, va_list a) {
    if (lv & (mLOG_ERROR | mLOG_FATAL) || strstr(mLogCategoryName(cat), "Debug")) { logs++; printf("LOG "); vprintf(f, a); puts(""); } }
static struct mLogger L = { .log = lg };
static uint32_t sym(const char *n) { for (int i = 0; i < ns; i++) if (!strcmp(sy[i].n, n)) return sy[i].a; fprintf(stderr, "no symbol %s\n", n); exit(3); }
static uint32_t num(const char *s) { char b[90]; strcpy(b, s); int off = 0; char *p = strchr(b, '+'); if (p) { off = strtol(p + 1, 0, 16); *p = 0; }
    char *e; int der = b[0] == '*'; uint32_t v = strtoul(b + der, &e, 16); if (*e || !b[der]) v = sym(b + der); if (der) v = c->busRead32(c, v); return v + off; }
static int key(const char *k) { const char *n[] = {"A","B","SELECT","START","RIGHT","LEFT","UP","DOWN","R","L"}; int r = 0; char b[60]; strcpy(b, k);
    for (char *t = strtok(b, "+"); t; t = strtok(0, "+")) { int i; for (i = 0; i < 10; i++) if (!strcmp(t, n[i])) break; if (i == 10) { fprintf(stderr, "key %s?\n", t); exit(3); } r |= 1 << i; } return r; }
// recorder: `rec file.mkv [scale]` ... `recstop`. Every emulated frame goes to ffmpeg (59.7275 fps), the sound to a wav-like temp file; recstop joins them.
// A .mkv piece keeps the sound uncompressed (good for joining pieces), a .mp4 piece is ready to watch (aac, faststart).
#define RATE 48000
static FILE *rv, *ra; static char rname[300]; static int rscale; static long rframes, rsamples;
static void soundrate(void) { for (int i = 0; i < 2; i++) { struct blip_t *b = c->getAudioChannel(c, i); blip_set_rates(b, c->frequency(c), RATE); blip_clear(b); } }
static void sound(void) { struct blip_t *l = c->getAudioChannel(c, 0), *r = c->getAudioChannel(c, 1); short b[2 * 4096]; int k;
    while ((k = blip_samples_avail(l)) > 0) { if (k > 4096) k = 4096; blip_read_samples(l, b, k, 1); blip_read_samples(r, b + 1, k, 1);
        if (ra) { fwrite(b, 4, k, ra); rsamples += k; } } }
static void recframe(void) { static unsigned char b[240 * 160 * 3]; unsigned char *o = b;
    for (unsigned i = 0; i < W * H; i++) { uint32_t v = vb[i]; *o++ = v; *o++ = v >> 8; *o++ = v >> 16; } fwrite(b, 1, W * H * 3, rv); rframes++; }
static void recstart(const char *f, int scale) { char m[900]; snprintf(rname, 300, "%s", f); rscale = scale; rframes = rsamples = 0; sound();
    snprintf(m, 900, "%s.pcm", f); ra = fopen(m, "wb");
    snprintf(m, 900, "ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s %ux%u -r 16777216/280896 -i - -vf scale=%u:%u:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p "
        "-colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset veryfast -tune animation -crf 22 -g 240 '%s.v.mkv'", W, H, W * scale, H * scale, f); rv = popen(m, "w"); }
static void recstop(void) { if (!rv) return; char m[1600]; pclose(rv); fclose(ra); rv = ra = 0; int mp4 = strstr(rname, ".mp4") != 0;
    snprintf(m, 1600, "ffmpeg -nostdin -y -v error -i '%s.v.mkv' -f s16le -ar %d -ac 2 -i '%s.pcm' -map 0:v -map 1:a -c:v copy %s '%s' && rm '%s.v.mkv' '%s.pcm'", rname, RATE, rname,
        mp4 ? "-c:a aac -b:a 128k -movflags +faststart" : "-c:a pcm_s16le", rname, rname, rname); int r = system(m);
    printf("REC %s %ld frames %ld samples, video %.3f s sound %.3f s%s\n", rname, rframes, rsamples, rframes * 280896. / 16777216, rsamples / (double) RATE, r ? " FAILED" : ""); }
static void run(int n, int k) { c->setKeys(c, k); while (n-- > 0) { c->runFrame(c); frames++; sound(); if (rv) recframe(); } c->setKeys(c, 0); }
static void shot(const char *n) { char p[400]; snprintf(p, 400, "%s/%s.png", out, n); FILE *f = fopen(p, "wb"); if (!f) { perror(p); return; }
    png_structp s = png_create_write_struct(PNG_LIBPNG_VER_STRING, 0, 0, 0); png_infop i = png_create_info_struct(s); png_init_io(s, f); png_set_compression_level(s, 3);
    png_set_IHDR(s, i, W, H, 8, PNG_COLOR_TYPE_RGB, 0, 0, 0); png_write_info(s, i); unsigned char r[1024];
    for (unsigned y = 0; y < H; y++) { for (unsigned x = 0; x < W; x++) { uint32_t v = vb[y * W + x]; r[x*3] = v; r[x*3+1] = v >> 8; r[x*3+2] = v >> 16; } png_write_row(s, r); }
    png_write_end(s, i); png_destroy_write_struct(&s, &i); fclose(f); }
static uint32_t sb;  // script bytes go to unused ROM space
static void b8(int v) { c->rawWrite8(c, sb++, -1, v); } static void b16(int v) { b8(v); b8(v >> 8); } static void b32(uint32_t v) { b16(v); b16(v >> 16); }
#define ROMBUF 0x09FFF000
static void go(void) { b8(2); uint32_t x = sym("sGlobalScriptContext"); c->busWrite8(c, x, 0); c->busWrite8(c, x + 1, 1); c->busWrite32(c, x + 4, 0); c->busWrite32(c, x + 8, ROMBUF);
    c->busWrite8(c, sym("sGlobalScriptContextStatus"), 0); }
int main(int n, char **v) {
    if (n < 5) return 2;
    setenv("TZ", "UTC", 1);
    mLogSetDefaultLogger(&L); out = v[3]; c = mCoreFind(v[1]); if (!c) return 2; c->init(c); mCoreInitConfig(c, NULL);
    c->desiredVideoDimensions(c, &W, &H); vb = calloc(W * H, sizeof *vb); c->setVideoBuffer(c, vb, W);
    if (!mCoreLoadFile(c, v[1])) return 2;
    c->loadSave(c, VFileOpen(v[4], O_CREAT | O_RDWR)); c->rtc.override = RTC_FAKE_EPOCH; c->rtc.value = 1782561600000LL;  /* the clock always starts at midday */ c->setAudioBufferSize(c, 2048); c->reset(c); soundrate();
    char p[400], l[4000]; snprintf(p, 400, "%s", v[1]); char *s = strrchr(p, '/'); strcpy(s ? s + 1 : p, "syms.txt"); FILE *f = fopen(p, "r");
    if (f) { sy = malloc(sizeof *sy * 900000); while (fgets(l, 400, f) && ns < 900000) { char t; if (sscanf(l, "%x %c %71[^\n]", &sy[ns].a, &t, sy[ns].n) == 3) ns++; } fclose(f); }
    f = fopen(v[2], "r"); if (!f) return 2;
    while (fgets(l, 4000, f)) { char *a[600]; int k = 0; char raw[4000]; strcpy(raw, l); for (char *t = strtok(l, " \t\r\n"); t && k < 600; t = strtok(0, " \t\r\n")) a[k++] = t;
        #define A(i, d) (k > i ? atoi(a[i]) : d)
        if (!k || a[0][0] == '#') continue;
        if (!strcmp(a[0], "wait")) run(A(1, 60), 0);
        else if (!strcmp(a[0], "press")) { run(A(2, 5), key(a[1])); run(A(3, 10), 0); }
        else if (!strcmp(a[0], "hold")) run(A(2, 16), key(a[1]));
        else if (!strcmp(a[0], "mash")) for (int i = A(2, 10); i > 0; i--) { run(5, key(a[1])); run(A(3, 20), 0); }
        else if (!strcmp(a[0], "shot")) shot(a[1]);
        else if (!strcmp(a[0], "film")) for (int i = 0; i < A(2, 10); i++) { char q[200]; if (k > 4) run(5, key(a[4])); run(A(3, 10), 0); snprintf(q, 200, "%s_%03d", a[1], i); shot(q); }
        else if (!strcmp(a[0], "save")) { struct VFile *q = VFileOpen(a[1], O_CREAT | O_TRUNC | O_RDWR); mCoreSaveStateNamed(c, q, SAVESTATE_SAVEDATA | SAVESTATE_RTC); q->close(q); }
        else if (!strcmp(a[0], "load")) { struct VFile *q = VFileOpen(a[1], O_RDONLY); if (!q || !mCoreLoadStateNamed(c, q, SAVESTATE_SAVEDATA | SAVESTATE_RTC)) printf("LOAD FAILED %s\n", a[1]); if (q) q->close(q); soundrate(); }
        else if (!strcmp(a[0], "rec")) { recstop(); recstart(a[1], A(2, 3)); }
        else if (!strcmp(a[0], "recstop")) recstop();
        else if (!strcmp(a[0], "peek")) { uint32_t x = num(a[1]); printf("f%ld %08x:", frames, x); for (int i = 0; i < A(2, 4); i++) printf(" %02x", c->busRead8(c, x + i)); puts(""); }
        else if (!strncmp(a[0], "poke", 4)) { uint32_t x = num(a[1]), d = num(a[2]); int z = atoi(a[0] + 4); if (z == 8) c->busWrite8(c, x, d); else if (z == 16) c->busWrite16(c, x, d); else c->busWrite32(c, x, d); }
        else if (!strcmp(a[0], "echo")) printf("f%ld %s", frames, raw);
        else if (!strcmp(a[0], "pc")) printf("f%ld pc %08x\n", frames, c->busRead32(c, 0x03007FFC));
        // start event script bytes: hex bytes, h:HEX (2 bytes), w:HEX-or-symbol (4 bytes)
        else if (!strcmp(a[0], "script")) { sb = ROMBUF; for (int i = 1; i < k; i++) if (a[i][0] == 'h' && a[i][1] == ':') b16(num(a[i] + 2)); else if (a[i][0] == 'w' && a[i][1] == ':') b32(num(a[i] + 2)); else b8(strtol(a[i], 0, 16)); go(); }
        else if (!strcmp(a[0], "goto")) { sb = ROMBUF; b8(5); b32(num(a[1])); go(); }                                        // run a script by its label
        else if (!strcmp(a[0], "warp")) { sb = ROMBUF; b8(0x39); b8(A(1, 0)); b8(A(2, 0)); b8(255); b16(A(3, 0)); b16(A(4, 0)); b8(0x27); go(); }  // decimal: group map x y
        else if (!strcmp(a[0], "call")) { uint32_t t = ROMBUF + 0x100, x[5] = {0}; for (int i = 0; i < 4 && i + 2 < k; i++) x[i] = num(a[i + 2]); x[4] = num(a[1]) | 1;  // call Func r0 r1 r2 r3 (hex or symbols): runs a C function of the game
            const uint16_t th[12] = {0xB510, 0x4805, 0x4905, 0x4A06, 0x4B06, 0x4C07, 0xF000, 0xF803, 0xBC10, 0xBC02, 0x4708, 0x4720};
            for (int i = 0; i < 12; i++) c->rawWrite16(c, t + 2 * i, -1, th[i]); for (int i = 0; i < 5; i++) c->rawWrite32(c, t + 24 + 4 * i, -1, x[i]);
            sb = ROMBUF; b8(0x23); b32(t | 1); b8(0x6b); go(); run(4, 0); }
        else if (!strcmp(a[0], "setvar")) { sb = ROMBUF; b8(0x16); b16(num(a[1])); b16(num(a[2])); b8(0x6b); go(); run(4, 0); }   // hex
        else if (!strcmp(a[0], "setflag")) { sb = ROMBUF; b8(0x29); b16(num(a[1])); b8(0x6b); go(); run(4, 0); }
        else { fprintf(stderr, "what? %s\n", raw); return 3; }
        fflush(stdout); }
    recstop(); printf("frames %ld, log lines %ld\n", frames, logs); c->deinit(c); return 0; }
