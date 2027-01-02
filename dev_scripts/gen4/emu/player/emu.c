// The emulator as a library for play.py: gcc -O2 -shared -fPIC -o emu.so emu.c -lmgba
#include <mgba/flags.h>
#include <mgba/core/core.h>
#include <mgba/core/config.h>
#include <mgba/core/log.h>
#include <mgba/core/serialize.h>
#include <mgba-util/vfs.h>
#include <mgba/internal/gba/gba.h>
#include <stdlib.h>
#include <fcntl.h>
static struct mCore*c; static color_t*buf; static unsigned W,H; static long frames;
static void logf_(struct mLogger*l,int cat,enum mLogLevel lv,const char*f,va_list a){}
static struct mLogger lg={.log=logf_};
int e_init(const char*rom,const char*sav){ mLogSetDefaultLogger(&lg); c=mCoreFind(rom); c->init(c); mCoreInitConfig(c,0); c->desiredVideoDimensions(c,&W,&H); buf=calloc(W*H,4); c->setVideoBuffer(c,buf,W); mCoreLoadFile(c,rom); c->loadSave(c,VFileOpen(sav,O_RDWR|O_CREAT|O_TRUNC)); c->reset(c); return W; }
void e_run(int n,int keys){ struct GBA*g=c->board; c->setKeys(c,keys); while(n>0){ g->video.frameskip=n>2?1000:0; if(n<=2) g->video.frameskipCounter=0; c->runFrame(c); frames++; n--; } }
void e_pic(unsigned char*o){ for(unsigned i=0;i<W*H;i++){ color_t v=buf[i]; o[i*3]=v; o[i*3+1]=v>>8; o[i*3+2]=v>>16; } }
unsigned e_r8(unsigned a){return c->busRead8(c,a);} unsigned e_r16(unsigned a){return c->busRead16(c,a);} unsigned e_r32(unsigned a){return c->busRead32(c,a);}
void e_block(unsigned a,unsigned n,unsigned char*o){ for(unsigned i=0;i<n;i++) o[i]=c->busRead8(c,a+i); }
void e_w8(unsigned a,unsigned v){c->busWrite8(c,a,v);} void e_w16(unsigned a,unsigned v){c->busWrite16(c,a,v);} void e_w32(unsigned a,unsigned v){c->busWrite32(c,a,v);}
int e_save(const char*p){ struct VFile*s=VFileOpen(p,O_RDWR|O_CREAT|O_TRUNC); int r=mCoreSaveStateNamed(c,s,SAVESTATE_ALL); s->close(s); return r; }
int e_load(const char*p){ struct VFile*s=VFileOpen(p,O_RDONLY); if(!s) return 0; int r=mCoreLoadStateNamed(c,s,SAVESTATE_ALL); s->close(s); return r; }
long e_frames(){return frames;}
