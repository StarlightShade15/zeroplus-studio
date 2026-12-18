typedef unsigned int u32;
typedef unsigned char u8;
struct Curve { u32 output[18]; u8 axis[6][256]; };
#ifndef HOST_TEST
struct {
    int (*type)[1]; /* BPF_MAP_TYPE_HASH, atomic replacement of one full profile */
    int (*max_entries)[1];
    u32 *key;
    struct Curve *value;
} zp_studio_v1 SEC(".maps");
static void *(*const lookup)(void *,void *)=(void *)1;
#else
static struct Curve *test_profile;
#endif
// Hat 0..7 clockwise, all other values are neutral.
static inline u32 decode(u32 h) {
    return ((h==7 || h<=1) << 14) | ((h>=1 && h<=3)<<15) |
           ((h>=3 && h<=5)<<16) | ((h>=5 && h<=7)<<17);
}
static inline u8 encode(u32 b) {
    int x=(int)((b>>15)&1) - (int)((b>>17)&1);
    int y=(int)((b>>16)&1) - (int)((b>>14)&1);
    if(y<0) return x<0 ? 7 : x>0 ? 1 : 0;
    if(y>0) return x<0 ? 5 : x>0 ? 3 : 4;
    return x<0 ? 6 : x>0 ? 2 : 8;
}
SEC("struct_ops/hid_device_event")
int zp_studio(unsigned long long *args)
{
    struct hid_bpf_ctx *ctx=(void *)args[0];
    if ((unsigned int)args[1]!=0 || ctx->size<10) return 0;
    u8 *p=hid_bpf_get_data(ctx,0,10);
    if (!p || p[0]!=1) return 0;
#ifndef HOST_TEST
    u32 zero=0;
    struct Curve *cfg=lookup(&zp_studio_v1,&zero);
#else
    struct Curve *cfg=test_profile;
#endif
    // Default during enumeration is the previous instant trigger behaviour.
    if (!cfg) {
        if(p[8] || (p[6]&4)) {p[6]|=4; p[8]=255;}
        if(p[9] || (p[6]&8)) {p[6]|=8; p[9]=255;}
        return 0;
    }
    u32 b=(p[5]>>4) | ((u32)p[6]<<4) | ((p[7]&3)<<12) | decode(p[5]&15);
    u32 left=cfg->axis[4][p[8] ? p[8] : ((b&64)?1:0)];
    u32 right=cfg->axis[5][p[9] ? p[9] : ((b&128)?1:0)];
    u32 out=0;
#pragma unroll
    for(int i=0;i<18;i++) {
        if(i!=6 && i!=7 && (b & (1u<<i))) out|=cfg->output[i];
    }
    u32 lmask=cfg->output[6], rmask=cfg->output[7];
    p[8]=(out&64)?255:(lmask&64)?left:(rmask&64)?right:0;
    p[9]=(out&128)?255:(lmask&128)?left:(rmask&128)?right:0;
    if(left) out |= lmask;
    if(right) out |= rmask;
    p[5]=(out<<4) | (((out^b)&0x3c000)?encode(out):(p[5]&15));
    p[6]=out>>4;
    p[7]=(p[7]&0xfc)|((out>>12)&3);
#pragma unroll
    for(int j=0;j<4;j++) p[j+1]=cfg->axis[j][p[j+1]];
    return 0;
}
