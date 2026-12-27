#include <stdlib.h>
#include <math.h>
static unsigned s=7;static float R(){s^=s<<13;s^=s>>17;s^=s<<5;return (s%1000003)/1000003.f;}
void erode(float*h,int n,int drops,float ke,float kd){int rad=3;float bw[49];int bi[49];int nb=0;float sw=0;for(int y=-rad;y<=rad;y++)for(int x=-rad;x<=rad;x++){float d=sqrtf(x*x+y*y);if(d<rad){bw[nb]=rad-d;bi[nb]=y*n+x;sw+=bw[nb];nb++;}}for(int i=0;i<nb;i++)bw[i]/=sw;
 for(int d=0;d<drops;d++){float x=R()*(n-10)+4,y=R()*(n-10)+4,dx=0,dy=0,v=1,w=1,sed=0;for(int k=0;k<70;k++){int xi=x,yi=y;float u=x-xi,q=y-yi;int i=yi*n+xi;float a=h[i],b=h[i+1],c=h[i+n],e=h[i+n+1];float gx=(b-a)*(1-q)+(e-c)*q,gy=(c-a)*(1-u)+(e-b)*u,H=a*(1-u)*(1-q)+b*u*(1-q)+c*(1-u)*q+e*u*q;dx=dx*.06f-gx*.94f;dy=dy*.06f-gy*.94f;float l=sqrtf(dx*dx+dy*dy);if(l<1e-7f)break;dx/=l;dy/=l;x+=dx;y+=dy;if(x<4||y<4||x>n-6||y>n-6)break;int X=x,Y=y;float U=x-X,Q=y-Y;int j=Y*n+X;float H2=h[j]*(1-U)*(1-Q)+h[j+1]*U*(1-Q)+h[j+n]*(1-U)*Q+h[j+n+1]*U*Q,dh=H2-H,cap=fmaxf(-dh,.01f)*v*w*4.f;
  if(sed>cap||dh>0){float dep=dh>0?fminf(dh,sed):(sed-cap)*kd;sed-=dep;h[i]+=dep*(1-u)*(1-q);h[i+1]+=dep*u*(1-q);h[i+n]+=dep*(1-u)*q;h[i+n+1]+=dep*u*q;}else{float er=fminf((cap-sed)*ke,-dh);for(int m=0;m<nb;m++)h[i+bi[m]]-=er*bw[m];sed+=er;}
  v=sqrtf(fmaxf(0,v*v-dh*4.f));w*=.985f;}}}
void thermal(float*h,int n,int it,float T){for(int k=0;k<it;k++)for(int y=1;y<n-1;y++)for(int x=1;x<n-1;x++){int i=y*n+x,o[4]={1,-1,n,-n};for(int m=0;m<4;m++){float d=h[i]-h[i+o[m]];if(d>T){float t=(d-T)*.24f;h[i]-=t;h[i+o[m]]+=t;}}}}
