#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/time.h>
#include <ucontext.h>
static unsigned long buf[1<<20]; static volatile int n;
static void h(int s, siginfo_t*i, void*c){ucontext_t*u=c; int k=__sync_fetch_and_add(&n,24); if(k+24<(1<<20)){buf[k]=u->uc_mcontext.gregs[REG_RIP];
 unsigned long bp=u->uc_mcontext.gregs[REG_RBP], sp=u->uc_mcontext.gregs[REG_RSP]; for(int j=1;j<24;j++){if(!(bp>sp&&bp-sp<(1<<21)&&!(bp&7)))break;buf[k+j]=((unsigned long*)bp)[1];sp=bp;bp=*(unsigned long*)bp;}}}
__attribute__((constructor)) static void a(void){struct sigaction s={0};s.sa_sigaction=h;s.sa_flags=SA_SIGINFO|SA_RESTART;sigaction(SIGPROF,&s,0);struct itimerval t={{0,1000},{0,1000}};setitimer(ITIMER_PROF,&t,0);}
__attribute__((destructor)) static void z(void){struct itimerval t={{0,0},{0,0}};setitimer(ITIMER_PROF,&t,0);FILE*f=fopen(getenv("PROF_OUT"),"w");FILE*m=fopen("/proc/self/maps","r");char l[512];while(fgets(l,512,m))fputs(l,f);fprintf(f,"--\n");for(int i=0;i<n&&i<(1<<20);i+=24){for(int j=0;j<24&&buf[i+j];j++)fprintf(f,"%lx ",buf[i+j]);fprintf(f,"\n");};fclose(f);}
