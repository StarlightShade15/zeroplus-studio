#define HOST_TEST
#include "studio.bpf.c"
static unsigned char *report;
unsigned char *hid_bpf_get_data(struct hid_bpf_ctx *ctx, unsigned int offset, unsigned long len) {
    return len<=ctx->allocated_size ? report+offset : 0;
}
int run(unsigned char *p, struct Curve *table, int size, int kind) {
    struct hid_bpf_ctx ctx={.allocated_size=size,.size=size};
    unsigned long long args[]={(unsigned long long)&ctx,kind,0};
    report=p; test_profile=table;
    return zp_studio(args);
}
int desc(unsigned char *p) {
    struct hid_bpf_ctx ctx={.allocated_size=4096,.size=160};
    unsigned long long args[]={(unsigned long long)&ctx};
    report=p;
    return zp_descriptor(args);
}
