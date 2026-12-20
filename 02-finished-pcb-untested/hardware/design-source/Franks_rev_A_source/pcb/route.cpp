#include <bits/stdc++.h>
using namespace std;
const double G=0.1,CL=0.21; const double VR=0.3; // via radius
int NX,NY; double W,H; struct Pad{int n;double x,y,w,h;int th;};
struct Seg{int l;double x1,y1,x2,y2;}; struct Via{double x,y;};
vector<double> wd;vector<int> rt;vector<Pad> pads;int GNDn;
vector<double> cls={.25,.5,.8}; // 4th: via
inline int id(int x,int y){return y*NX+x;}
vector<int> hard[4][2]; // -1 free, -2 blocked, n only net n
vector<unsigned short> soft[4][2]; vector<float> hist[2];
double R(int c){return c<3?cls[c]/2:VR;}
void mark(vector<int>&g,int i,int n){ if(g[i]==-1)g[i]=n; else if(g[i]!=n)g[i]=-2;}
template<class F> void box(double x0,double y0,double x1,double y1,F f){int a=max(0,(int)floor(x0/G)),b=min(NX-1,(int)ceil(x1/G)),c=max(0,(int)floor(y0/G)),d=min(NY-1,(int)ceil(y1/G));for(int y=c;y<=d;y++)for(int x=a;x<=b;x++)f(x,y,x*G,y*G);}
double dseg(double px,double py,const Seg&s){double dx=s.x2-s.x1,dy=s.y2-s.y1,l=dx*dx+dy*dy,t=l?max(0.,min(1.,((px-s.x1)*dx+(py-s.y1)*dy)/l)):0;return hypot(px-s.x1-t*dx,py-s.y1-t*dy);}
struct Route{vector<Seg>s;vector<Via>v;}; vector<Route> routes;
void stamp(int n,int sg){auto&r=routes[n];
 for(int c=0;c<4;c++){
  // unique cells per net not needed: counts are symmetric
  for(auto&s:r.s){double q=wd[n]/2+CL+R(c);box(min(s.x1,s.x2)-q,min(s.y1,s.y2)-q,max(s.x1,s.x2)+q,max(s.y1,s.y2)+q,[&](int x,int y,double X,double Y){if(dseg(X,Y,s)<q-1e-6)soft[c][s.l][id(x,y)]+=sg;});}
  for(auto&v:r.v){double q=VR+CL+R(c);box(v.x-q,v.y-q,v.x+q,v.y+q,[&](int x,int y,double X,double Y){if(hypot(X-v.x,Y-v.y)<q-1e-6)for(int l=0;l<2;l++)soft[c][l][id(x,y)]+=sg;});}
 }}
int main(int ac,char**av){ifstream f("in.txt");int N;f>>W>>H>>GNDn>>N;NX=lround(W/G)+1;NY=lround(H/G)+1;wd.resize(N);rt.resize(N);for(int i=0;i<N;i++)f>>wd[i]>>rt[i];int P;f>>P;pads.resize(P);for(auto&p:pads)f>>p.n>>p.x>>p.y>>p.w>>p.h>>p.th;
 int K;f>>K;vector<array<double,3>>np(K);for(auto&k:np)f>>k[0]>>k[1]>>k[2];double kx0,ky0,kx1,ky1;f>>kx0>>ky0>>kx1>>ky1;
 int S=NX*NY;for(int c=0;c<4;c++)for(int l=0;l<2;l++){hard[c][l].assign(S,-1);soft[c][l].assign(S,0);}for(int l=0;l<2;l++)hist[l].assign(S,0);
 for(int c=0;c<4;c++)for(int l=0;l<2;l++){auto&g=hard[c][l];double r=R(c);
  for(int y=0;y<NY;y++)for(int x=0;x<NX;x++){double X=x*G,Y=y*G;if(X<.4+r||Y<.4+r||X>W-.4-r||Y>H-.4-r||(X>kx0-r&&Y>ky0-r&&Y<ky1+r))g[id(x,y)]=-2;}
  for(auto&p:pads){if(!p.th&&l==1)continue;double q=CL+r;box(p.x-p.w/2-q,p.y-p.h/2-q,p.x+p.w/2+q,p.y+p.h/2+q,[&](int x,int y,double X,double Y){double dx=max(0.,fabs(X-p.x)-p.w/2),dy=max(0.,fabs(Y-p.y)-p.h/2);if(hypot(dx,dy)<q-1e-6)mark(g,id(x,y),p.n);});}
  for(auto&k:np){double q=k[2]/2+.25+r;box(k[0]-q,k[1]-q,k[0]+q,k[1]+q,[&](int x,int y,double X,double Y){if(hypot(X-k[0],Y-k[1])<q)g[id(x,y)]=-2;});}}
 // no vias inside any SMD pad
 for(auto&p:pads)box(p.x-p.w/2-VR,p.y-p.h/2-VR,p.x+p.w/2+VR,p.y+p.h/2+VR,[&](int x,int y,double X,double Y){if(fabs(X-p.x)<p.w/2+VR-.01&&fabs(Y-p.y)<p.h/2+VR-.01)hard[3][0][id(x,y)]=-2;});
 routes.resize(N);vector<vector<int>> np2(N);for(int i=0;i<P;i++)np2[pads[i].n].push_back(i);
 vector<int> order;for(int n=0;n<N;n++)if(rt[n]&&np2[n].size()>1)order.push_back(n);
 auto span=[&](int n){double a=1e9,b=-1e9,c=1e9,d=-1e9;for(int i:np2[n]){a=min(a,pads[i].x);b=max(b,pads[i].x);c=min(c,pads[i].y);d=max(d,pads[i].y);}return b-a+d-c;};
 sort(order.begin(),order.end(),[&](int a,int b){return wd[a]!=wd[b]?wd[a]>wd[b]:span(a)<span(b);});
 vector<float> dist(2*S);vector<int> prev(2*S);mt19937 rng(atoi(ac>1?av[1]:"1"));
 vector<char> bad(N,0);double pf=.5;int it,conf=1,fail=0;
 auto conflicts=[&](int n){int c=wd[n]<.3?0:wd[n]<.6?1:2;int k=0;for(auto&s:routes[n].s){int m=max(1,(int)lround(max(fabs(s.x2-s.x1),fabs(s.y2-s.y1))/G));for(int i=0;i<=m;i++){int q=id(lround((s.x1+(s.x2-s.x1)*i/m)/G),lround((s.y1+(s.y2-s.y1)*i/m)/G));if(soft[c][s.l][q]){k++;hist[s.l][q]+=.6;}}}for(auto&v:routes[n].v){int q=id(lround(v.x/G),lround(v.y/G));if(soft[3][0][q]||soft[3][1][q]){k++;hist[0][q]+=.6;hist[1][q]+=.6;}}return k;};
 for(it=0;it<150;it++){conf=0;fail=0;
  for(int n:order){int c=wd[n]<.3?0:wd[n]<.6?1:2;
   if(it){stamp(n,-1);if(!conflicts(n)&&it>1&&!bad[n]){stamp(n,1);continue;}}
   bad[n]=0;routes[n]=Route();auto&ps=np2[n];vector<char> done(ps.size(),0);vector<int> tree;
   auto padcells=[&](int pi){vector<int> o;auto&p=pads[pi];double kk=p.th?.6:1;double sx=max(0.,p.w/2*kk-wd[n]/2),sy=max(0.,p.h/2*kk-wd[n]/2);box(p.x-sx-.051,p.y-sy-.051,p.x+sx+.051,p.y+sy+.051,[&](int x,int y,double X,double Y){if(fabs(X-p.x)<=sx+.051&&fabs(Y-p.y)<=sy+.051){o.push_back(id(x,y));if(p.th)o.push_back(S+id(x,y));}});return o;};
   for(int q:padcells(ps[0]))tree.push_back(q);done[0]=1;
   for(size_t k=1;k<ps.size();k++){
    fill(dist.begin(),dist.end(),1e18f);priority_queue<pair<float,int>,vector<pair<float,int>>,greater<>> pq;for(int q:tree){dist[q]=0;prev[q]=-1;pq.push({0,q});}
    unordered_map<int,int> tgt;for(size_t j=0;j<ps.size();j++)if(!done[j])for(int q:padcells(ps[j]))tgt[q]=j;
    int hit=-1;while(!pq.empty()){auto[d,q]=pq.top();pq.pop();if(d>dist[q])continue;if(tgt.count(q)){hit=q;break;}int l=q/S,g=q%S,x=g%NX,y=g/NX;
     for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)if(a||b){int u=x+a,v=y+b;if(u<0||v<0||u>=NX||v>=NY)continue;int h=id(u,v);int hh=hard[c][l][h];if(hh!=-1&&hh!=n)continue;double len=(a&&b)?1.41421:1;double cost=len*(1+hist[l][h]+soft[c][l][h]*pf)*(l?1.5:1);int t=l*S+h;if(d+cost<dist[t]-1e-5){dist[t]=d+cost;prev[t]=q;pq.push({dist[t],t});}}
     int h0=hard[3][0][g],h1=hard[3][1][g];if((h0==-1||h0==n)&&(h1==-1||h1==n)){double cost=14+(soft[3][0][g]+soft[3][1][g])*pf*8+hist[0][g]*4;int t=(1-l)*S+g;if(d+cost<dist[t]-1e-5){dist[t]=d+cost;prev[t]=q;pq.push({dist[t],t});}}}
    if(hit<0){fail++;bad[n]=1;if(it%10==0)fprintf(stderr,"it %d net %d no path\n",it,n);break;}
    done[tgt[hit]]=1;for(int q:padcells(ps[tgt[hit]]))tree.push_back(q);
    vector<int> path;for(int q=hit;q!=-1;q=prev[q]){path.push_back(q);tree.push_back(q);}
    for(size_t i=0;i+1<path.size();){int a=path[i],b=path[i+1];if(a/S!=b/S){routes[n].v.push_back({(a%S%NX)*G,(a%S/NX)*G});i++;continue;}int dx=(b%S%NX)-(a%S%NX),dy=(b%S/NX)-(a%S/NX);size_t j=i+1;while(j+1<path.size()&&path[j+1]/S==a/S&&(path[j+1]%S%NX)-(path[j]%S%NX)==dx&&(path[j+1]%S/NX)-(path[j]%S/NX)==dy)j++;int e=path[j];routes[n].s.push_back({a/S,(a%S%NX)*G,(a%S/NX)*G,(e%S%NX)*G,(e%S/NX)*G});i=j;}
   }
   stamp(n,1);}
  for(int n:order){stamp(n,-1);int k=conflicts(n);stamp(n,1);if(k)conf++;}
  pf=min(pf*1.35,60.);if(it%5==0||!conf)fprintf(stderr,"it %d conflicted nets %d fail %d\n",it,conf,fail);if(!conf&&!fail)break;}
 ofstream o("out.txt");o.precision(8);for(int n:order){for(auto&s:routes[n].s)o<<"T "<<n<<" "<<s.l<<" "<<s.x1<<" "<<s.y1<<" "<<s.x2<<" "<<s.y2<<" "<<wd[n]<<"\n";for(auto&v:routes[n].v)o<<"V "<<n<<" "<<v.x<<" "<<v.y<<"\n";}
 return conf||fail;}
