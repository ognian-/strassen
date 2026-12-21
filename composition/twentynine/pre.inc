// At the lower corner of a surviving box, reconstruct one true pre-edit
// IX minimizer on each side. Both are legal competitors throughout the box.
map<Point, array<Row,2>> competitors;
long long priced=0, tighter=0, rejected=0;
array<Row,2> pre(const Point& lo) {
  auto it=competitors.find(lo);
  if(it!=competitors.end()) return it->second;
  copy(lo.begin(),lo.end(),weights);
  assert(!weights[edit]);
  excess(1);
  array<Row,2> out{};
  for(int s=0;s<2;s++){
    int m=0;
    for(;;){
      int j=0;
      for(;j<arity[m];++j){
        int i=nxt[m][j];
        auto &r=rows[1][m][i];
        Z bill=r[s]+(j?opt[m|(1<<i)][s]:0);
        for(int h=0;h<10;++h)bill+=r[h+2]*weights[h];
        if(bill!=opt[m][s])continue;
        for(int h=0;h<12;h++)out[s][h]+=r[h];
        m|=1<<i;
        break;
      }
      if(!j)break;
      assert(m<768);
    }
  }
  return competitors[lo]=out;
}
