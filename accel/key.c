/* A new RSA key, made by .NET's own library, as the SDK would make it. */
#include <dlfcn.h>
#include <stdint.h>
#include <string.h>

/* Writes the private key as PKCS #8 has it. The length, or -1. */
int64_t accel_key(const uint8_t *path, size_t path_n, int32_t bits, uint8_t *to, size_t room) {
    char name[4096];
    if (path_n >= sizeof name) return -1;
    memcpy(name, path, path_n);
    name[path_n] = 0;
    void *l = dlopen(name, RTLD_NOW | RTLD_LOCAL);
    if (!l) return -1;
    int32_t (*begin)(void) = dlsym(l, "CryptoNative_EnsureOpenSslInitialized");
    void *(*make)(int32_t) = dlsym(l, "CryptoNative_RsaGenerateKey");
    int32_t (*size)(void *, int32_t *) = dlsym(l, "CryptoNative_GetPkcs8PrivateKeySize");
    int32_t (*encode)(void *, uint8_t *) = dlsym(l, "CryptoNative_EncodePkcs8PrivateKey");
    void (*drop)(void *) = dlsym(l, "CryptoNative_EvpPkeyDestroy");
    if (!begin || !make || !size || !encode || !drop || begin() != 0) return -1;
    void *key = make(bits);
    if (!key) return -1;
    int32_t n = 0;
    int64_t made = -1;
    if (size(key, &n) == 1 && n > 0 && (size_t)n <= room) made = encode(key, to);
    drop(key);
    return made;
}
