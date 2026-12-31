// Included by retirement.py before the unchanged LVI physical transition code.
// Intern 2,048-bit coalition functions. The cartesian law and the terminal
// identifier remain in the previous state implementation.
using Table = array<uint64_t,32>;
vector<Table> functions(1);
map<Table,int> numbering;
unordered_map<uint64_t,int> memo;
int intern(Table x){
 auto [it, fresh] = numbering.emplace(x, functions.size());
 if (fresh) functions.push_back(x);
 return it->second;
}
int terminal(int h){
 static int code[11] = {};
 assert(h>=0 && h<11);
 if(!code[h]){
  Table z = {};
  for(unsigned s=0; s<2048; ++s) if (s>>h & 1u) z[s/64] |= uint64_t(1)<<(s%64);
  code[h]=intern(z);
 }
 return code[h];
}
int combine(int a,int b,bool both){
 if(a==b) return a;
 if(a>b) swap(a,b);
 auto key = ((uint64_t(a)<<32) | unsigned(b))*2 + both;
 auto [it,fresh]=memo.try_emplace(key,0);
 if(fresh){
  Table z;
  for(unsigned j=0;j<32;++j)
   z[j]= both ? functions[a][j]&functions[b][j] : functions[a][j]|functions[b][j];
  it->second=intern(z);
 }
 return it->second;
}
void dump(V x, int seat){
 cout<<seat<<' '<<x.m<<' '<<x.n<<' ';
 for(auto h:{x.M,x.N}) for(auto q:functions[h]) cout<<q<<' ';
 cout<<'\n';
}
