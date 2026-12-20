#include <math.h>
// tri: n*3 verts (screen x,y,depth) ; col: n*3 ; img w*h*3 ; zb w*h
void rast(int n,const float*t,const float*c,int w,int h,float*img,float*zb){
 for(int i=0;i<n;i++){const float*a=t+9*i,*b=a+3,*d=a+6;float A=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]);if(fabsf(A)<1e-9)continue;
  int x0=fmaxf(0,floorf(fminf(a[0],fminf(b[0],d[0])))),x1=fminf(w-1,ceilf(fmaxf(a[0],fmaxf(b[0],d[0])))),y0=fmaxf(0,floorf(fminf(a[1],fminf(b[1],d[1])))),y1=fminf(h-1,ceilf(fmaxf(a[1],fmaxf(b[1],d[1]))));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;float u=((b[0]-px)*(d[1]-py)-(b[1]-py)*(d[0]-px))/A,v=((d[0]-px)*(a[1]-py)-(d[1]-py)*(a[0]-px))/A,s=1-u-v;if(u<-1e-4||v<-1e-4||s<-1e-4)continue;
   float z=u*a[2]+v*b[2]+s*d[2];if(z<zb[y*w+x]){zb[y*w+x]=z;for(int k=0;k<3;k++)img[3*(y*w+x)+k]=c[3*i+k];}}}}
