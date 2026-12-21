/* OrionPlay - Campo magnetico. Original X11 game, no external artwork.
 * Link the X11 runtime at startup so the same build can self-test on QEMU. */
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
#include <time.h>
#include <unistd.h>
#include <string.h>
typedef void *Display;
typedef unsigned long Window;
typedef void *GC;
typedef union {int type; long pad[24];} Event;
#define FN(ret,name,args) ret (*name)args=dlsym(lib,#name); if(!name)return 4
static int score=0, player=2, x=830, y=2, lost=0;
static void tick(void){
 if(lost)return;
 x-=6+(score>18?18:score);
 if(x<112 && x>48 && player==y){lost=1;return;}
 if(x<0){score++;x=842;y=rand()%5;}
}
int main(int argc,char **argv){
 if(argc==2 && !strcmp(argv[1],"--self-test")){
  player=0;for(int i=0;i<140;i++)tick();
  if(score!=1||lost)return 9;
  player=y; for(int i=0;i<126;i++)tick();
  if(!lost)return 10;
  puts("OrionPlay / Campo magnetico / OK");return 0;
 }
 void *lib=dlopen("libX11.so.6",RTLD_NOW);if(!lib)return 3;
 FN(Display,XOpenDisplay,(const char*));FN(int,XDefaultScreen,(Display));
 FN(Window,XRootWindow,(Display,int));FN(Window,XCreateSimpleWindow,(Display,Window,int,int,unsigned,unsigned,unsigned,unsigned long,unsigned long));
 FN(GC,XCreateGC,(Display,Window,unsigned long,void*));FN(int,XSelectInput,(Display,Window,long));
 FN(int,XMapWindow,(Display,Window));FN(int,XPending,(Display));FN(int,XNextEvent,(Display,Event*));
 FN(unsigned long,XLookupKeysym,(Event*,int));FN(int,XSetForeground,(Display,GC,unsigned long));
 FN(int,XFillRectangle,(Display,Window,GC,int,int,unsigned,unsigned));
 FN(int,XDrawString,(Display,Window,GC,int,int,const char*,int));FN(int,XFlush,(Display));
 FN(int,XStoreName,(Display,Window,const char*));FN(int,XCloseDisplay,(Display));
 Display d=XOpenDisplay(NULL);if(!d)return 5;
 Window win=XCreateSimpleWindow(d,XRootWindow(d,XDefaultScreen(d)),0,0,900,520,0,0,0x081628);
 GC gc=XCreateGC(d,win,0,NULL);XSelectInput(d,win,1);XStoreName(d,win,"OrionPlay | Campo magnetico");XMapWindow(d,win);
 srand(time(NULL));
 for(;;){
   while(XPending(d)){
    Event e;XNextEvent(d,&e);if(e.type!=2)continue;
    unsigned long k=XLookupKeysym(&e,0);
    if(k==0xff1b){XCloseDisplay(d);return 0;}
    if(k==0xff52&&player>0)player--;
    if(k==0xff54&&player<4)player++;
    if(k==0xff0d&&lost){score=lost=0;x=830;}
   }
   tick();
   #define RECT(c,a,b,w,h) do{XSetForeground(d,gc,c);XFillRectangle(d,win,gc,a,b,w,h);}while(0)
   RECT(0x081628,0,0,900,520);
   for(int lane=0;lane<5;lane++){RECT(0x163145,24,80+lane*78,850,70);}
   RECT(0x5cf0cf,74,101+78*player,32,28);RECT(0xff755c,x,98+78*y,31,34);
   char line[180];snprintf(line,sizeof(line),"CAMPO MAGNETICO    /    %d    /    %s",score,lost?"Impatto! Invio per riprovare":"Su e giu per evitare gli ostacoli. Esc per uscire");
   XSetForeground(d,gc,0xe6f8fb);XDrawString(d,win,gc,35,48,line,strlen(line));XFlush(d);usleep(20000);
 }
}
