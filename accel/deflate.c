/* .NET's own compressor. A PDB inside an assembly has to be compressed byte for byte as the compiler did
   it, and that depends on the library, so we use the one that came with the runtime it ran on. */
#include <dlfcn.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

typedef struct { const uint8_t *in; uint8_t *out; const char *message; void *state; uint32_t in_left, out_left; } stream;

static void *library(const uint8_t *path, size_t n) {
    char name[4096];
    if (n >= sizeof name) return 0;
    memcpy(name, path, n);
    name[n] = 0;
    return dlopen(name, RTLD_NOW | RTLD_LOCAL);
}

/* Compresses `d`, handed over in pieces that end at `cuts`, as DeflateStream does: it takes the output 8192
   bytes at a time, and where it stops for that shows in the result. A cut at UINT32_MAX is a flush. The length, or -1. */
int64_t accel_deflate(const uint8_t *path, size_t path_n, const uint8_t *d, size_t n, const uint32_t *cuts, size_t cuts_n, uint8_t *to, size_t room) {
    void *l = library(path, path_n);
    if (!l) return -1;
    int32_t (*init)(stream *, int32_t, int32_t, int32_t, int32_t, int32_t) = dlsym(l, "CompressionNative_DeflateInit2_");
    int32_t (*step)(stream *, int32_t) = dlsym(l, "CompressionNative_Deflate");
    int32_t (*end)(stream *) = dlsym(l, "CompressionNative_DeflateEnd");
    stream s = {0};
    if (!init || !step || !end || init(&s, 6, 8, -15, 8, 0) != 0) return -1;
    size_t at = 0, made = 0;
    for (size_t i = 0; i <= cuts_n; i++) {
        int last = i == cuts_n, flush = !last && cuts[i] == UINT32_MAX;
        if (last || flush) { s.in = 0; s.in_left = 0; }
        else {
            if (cuts[i] < at || cuts[i] > n) { end(&s); return -1; }
            s.in = d + at; s.in_left = cuts[i] - at; at = cuts[i];
        }
        for (;;) {
            if (room - made < 8192) { end(&s); return -1; }
            s.out = to + made; s.out_left = 8192;
            int32_t r = step(&s, last ? 4 : flush ? 2 : 0);
            uint32_t got = 8192 - s.out_left;
            made += got;
            if (last) { if (r == 1) break; if (r != 0 || got == 0) { end(&s); return -1; } }
            else if (flush) { if (got == 0 || r != 0) break; }
            else if (got == 0 || (s.in_left == 0 && got < 8192)) break;
        }
    }
    end(&s);
    return (int64_t)made;
}

/* The reverse, into exactly `room` bytes. The length, or -1. */
int64_t accel_inflate(const uint8_t *path, size_t path_n, const uint8_t *d, size_t n, uint8_t *to, size_t room) {
    void *l = library(path, path_n);
    if (!l) return -1;
    int32_t (*init)(stream *, int32_t) = dlsym(l, "CompressionNative_InflateInit2_");
    int32_t (*step)(stream *, int32_t) = dlsym(l, "CompressionNative_Inflate");
    int32_t (*end)(stream *) = dlsym(l, "CompressionNative_InflateEnd");
    stream s = {0};
    if (!init || !step || !end || n > UINT32_MAX || room > UINT32_MAX || init(&s, -15) != 0) return -1;
    s.in = d; s.in_left = (uint32_t)n; s.out = to; s.out_left = (uint32_t)room;
    int32_t r = step(&s, 4);
    end(&s);
    return r == 1 && s.out_left == 0 ? (int64_t)room : -1;
}

/* How many seconds local time was ahead of UTC at `at`, by `TZ` or the settings of the computer, as .NET has it. */
int64_t accel_offset(int64_t at) {
    time_t t = (time_t)at;
    struct tm l;
    return localtime_r(&t, &l) ? (int64_t)l.tm_gmtoff : 0;
}
