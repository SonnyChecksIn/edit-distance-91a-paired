// Integer closure and charge check on sorted keys. No group graph is consumed.
#include <bits/stdc++.h>
using namespace std;
using U=uint32_t;using L=uint64_t;using Z=__int128_t;
void need(bool b){if(!b){cerr<<"failed key, value or transition check\n";exit(2);}}
string decimal(Z x){if(x<0)return "-"+decimal(-x);if(x<10)return string(1,char(48+x));return decimal(x/10)+char(48+x%10);}
int w; U n,B;
vector<array<long,5>> f;
vector<U> flip,ranked;
vector<L> bitmap;
L slot(U a,U b){return L(3*(a/6)+a%3)*B+b;}
U findrow(U a,U b){
 if(a%6>=3){a=flip[a];b=flip[b];}
 L t=slot(a,b),mask=L(1)<<(t%64),x=bitmap[t/64];
 need(x&mask);
 return ranked[t/64]+popcount(x&(mask-1));
}
struct Move{U next;int delta;};
vector<array<Move,6>> trans;
vector<U> letters;
constexpr L D=L(1)<<60;
L price[256][3][2];
template<class T> array<Z,5> direction(U a,U b,U j,const T& f){
 int drop=(a/(B/6)+3*(b%6>=3))%6;
 Z q[2][3];
 for(int x=0;x<=1;x++)for(int k=0;k<3;k++){
  auto [right,g]=trans[b][3*x+k];
  U left=(a*6+3*x+1-g)%B;
  U id=findrow(left,right);
  Z entry=f[id][drop==5?2:drop];
  q[x][k]=entry*price[2*letters[a]+x][g+1][entry>=0];
 }
 array<Z,5> R;
 for(int d=0;d<6;d++){
  int bit=(d/3)^(a%6>=3),k=d%3;
  Z cost=q[bit][k]+max(q[1-bit][k],q[1-bit][min(2,k+1)]);
  Z r=Z(f[j][d==5?2:d])*D-cost;
  if(d==5)R[2]=min(R[2],r);else R[d]=r;
 }
 return R;
}
int main(int argc,char**argv){
 need((argc==4||argc==5||argc==6)&&endian::native==endian::little);
 w=stoi(argv[1]);need(w==3||w==7);
 B=1;for(int j=0;j<w;j++)B*=6;
 n=w==7?448333724:7242;
 for(int i=0;i<(2<<w);i++)for(auto&v:price[i]){
  need(bool(cin>>v[0]>>v[1])&&v[0]>0&&v[1]<=2*D&&v[0]<=v[1]&&v[1]-v[0]<=1);
 }
 ifstream keys(argv[2],ios::binary),cols(argv[3],ios::binary);
 bool update=argc==6;
 bool profile=argc==5;
 if(profile)need(string(argv[4])=="profile");
 vector<array<int32_t,5>> old;
 f.resize(n);
 if(update){
  old.resize(n);
  need(bool(cols.read((char*)old.data(),20L*n))&&cols.peek()==EOF);
 }else need(bool(cols.read((char*)f.data(),40L*n))&&cols.peek()==EOF);
 bitmap.resize((L(B/2)*B+63)/64);
 vector<L> code(n);
 for(U i=0;i<n;i++){
  need(bool(keys.read((char*)&code[i],w==3?4:8)));
  need((i==0||code[i]>code[i-1])&&code[i]<L(B)*B&&code[i]/B%6<3);
  L t=slot(code[i]/B,code[i]%B);
  bitmap[t/64]|=L(1)<<(t%64);
 }
 need(keys.peek()==EOF);
 U sum=0;ranked.resize(bitmap.size());
 for(L i=0;i<bitmap.size();i++){ranked[i]=sum;sum+=popcount(bitmap[i]);}
 need(sum==n);
 flip.resize(B);letters.resize(B);trans.resize(B);
 for(U a=0;a<B;a++){
  int digits[7];U v=a;
  for(int k=0;k<w;k++){digits[k]=v%6;v/=6;letters[a]|=(digits[k]/3)<<k;}
  for(int k=w-1;k>=0;k--)flip[a]=6*flip[a]+(digits[k]+3)%6;
  for(int x=0;x<2;x++)for(int z=0;z<3;z++){
   int carry=z-1;U r=0;
   for(int k=w-1;k>=0;k--){
    int y=digits[k]/3,d=digits[k]%3-1;
    int g=min({1,d+1+carry,d+(x!=y)});
    int slope=d+carry-g;
    need(abs(slope)<=1&&abs(g)<=1);
    r=6*r+3*y+slope+1;carry=g;
   }
   trans[a][3*x+z]={r,carry};
  }
 }
 // Equal zero padding, backward edit slopes +1.
 U seed=2*(B-1)/5;findrow(seed,seed);
 constexpr long scale=10000000;
 auto low=[](auto& x){return *min_element(x.begin(),x.end());};
 if(update){
  int sweeps=stoi(argv[5]);need(1<=sweeps&&sweeps<=64);
  vector<array<long,5>> next;
  auto step=[&](const auto &src,auto &dst,long factor){
   #pragma omp parallel for schedule(dynamic,4096)
   for(U i=0;i<n;i++){
    U a=code[i]/B,b=code[i]%B,j=findrow(b,a);
    if(j<i)continue;
    auto r=direction(b,a,i,src),s=direction(a,b,j,src);
    auto put=[&](U x,U y,auto& u,auto& v){
     long h=low(src[y]);Z t=low(v);
     for(int e=0;e<5;e++){
      long p=src[x][e];
      need(p+h>=1);
      Z avail=min(u[e]+t,Z(p+h)*D-Z(scale/factor)*D);
      Z after=Z(p)*factor-(max(Z(0),avail)*factor*2)/(5*Z(D));
      need(after>-(Z(1)<<56)&&after<(Z(1)<<56));
      dst[x][e]=long(after);
     }
    };
    put(i,j,r,s);
    if(i!=j)put(j,i,s,r);else need(r==s);
   }
  };
  step(old,f,scale);
  vector<array<int32_t,5>>().swap(old);
  if(sweeps>1){
   next.resize(n);
   for(int k=1;k<sweeps;k++){
    step(f,next,1);f.swap(next);
    cerr<<"finished "<<k+1<<" sweeps"<<endl;
   }
  }
  ofstream out(argv[4],ios::binary);out.write((char*)f.data(),40L*n);out.close();need(bool(out));
 }
 long mx=0;
 #pragma omp parallel for reduction(max:mx)
 for(U i=0;i<n;i++)for(long p:f[i]){
   need(p>-(1L<<56)&&p<(1L<<56));mx=max(mx,abs(p));
 }
 Z minGap=Z(1)<<124;long minH=LONG_MAX;L pairs=0;
 constexpr long grid=10000000000000000L;
 long gain=grid/1000000;
 long cap[4096];fill_n(cap,4096,grid/5000);
 U bits=(1u<<w)-1;
 auto history=[&](U arm){U t=letters[arm];return min(t,t^bits);};
 #pragma omp parallel for schedule(dynamic,4096) reduction(min:minGap,minH,gain,cap[:4096]) reduction(+:pairs)
 for(U i=0;i<n;i++){
  U a=code[i]/B,b=code[i]%B,j=findrow(b,a);
  if(j<i)continue;
  pairs++;
  long mass=low(f[i])+low(f[j]);
  need(mass>0);
  auto r=direction(b,a,i,f),s=direction(a,b,j,f);
  Z gap=low(r)+low(s);
  minH=min(minH,mass);minGap=min(minGap,gap);
  if(profile){
   auto bound=[&](U arm,U row,auto& u,Z other){
    U id=64*history(arm)+history(arm==a?b:a);
    for(int e=0;e<5;e++){
     Z charge=Z(f[row][e])*D-u[e];
     Z z=u[e]+other-4*Z(mx)-1;
     if(z<0){cap[id]=0;continue;}
     if(charge>0){
      Z unit=(charge+grid-1)/grid;
      if(z<unit*(grid/5000))cap[id]=min(cap[id],long(z/unit));
     }
    }
   };
   bound(a,j,s,low(r));bound(b,i,r,low(s));
  }
  if(update){
   long hi=*max_element(f[i].begin(),f[i].end())+*max_element(f[j].begin(),f[j].end());
   Z excess=gap-12*Z(mx)-1;
   if(excess<0)gain=0;
   else if(excess<Z(hi)*(D/grid+1)*(grid/1000000)){
    for(int e=0;e<5;e++)for(int t=0;t<5;t++){
     Z z=r[e]+s[t]-12*Z(mx)-1;
     Z unit=(Z(f[i][e]+f[j][t])*D+grid-1)/grid;
     if(z<unit*(grid/1000000))gain=min(gain,long(z/unit));
    }
   }
  }
 }
 cout<<n<<" "<<pairs<<" "<<minH<<" "<<decimal(minGap);
 if(update)cout<<" "<<min(gain,grid/1000000);
 if(profile)for(int h=0;h<(1<<(w-1));h++)for(int k=0;k<(1<<(w-1));k++)cout<<" "<<min(cap[h*64+k],grid/5000);
 cout<<endl;
 need(minH>0&&minGap>0);
}
