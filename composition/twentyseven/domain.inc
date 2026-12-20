// Propagate the individual prefix constraints once before testing pairs.
struct Range {
  Bounds lo{},hi{};
  bool valid;
  Range(Case &c, int budget) {
    hi.fill(budget);
    strengthen(c,budget+1);
    valid = propagate(c.eq, lo, hi, budget);
  }
};

void across(int limit) {
  vector<Range> span[2];
  long long drops[2] = {};
  for(int j=0;j<2;j++)
    for(auto &c:sides[j]) {
      span[j].emplace_back(c,limit-1);
      drops[j]+=!span[j].back().valid;
    }
  long long touched = 0;
  for(wi=0;wi<(int)sides[0].size();wi++) {
    auto &u=span[0][wi];
    if(!u.valid) continue;
    for(vi=0;vi<(int)sides[1].size();vi++) {
      auto &v=span[1][vi];
      if(!v.valid) continue;
      Bounds lo,hi;
      int needed=0;
      for(int j=0;j<8;j++){
        lo[j]=max(u.lo[j],v.lo[j]);
        hi[j]=min(u.hi[j],v.hi[j]);
        if(hi[j]<lo[j]) {needed=limit;break;}
        needed+=lo[j];
      }
      if(needed>=limit) continue;
      ++touched;
      try{resolve(sides[0][wi],sides[1][vi],limit,lo,hi);}
      catch(int){cout<<wi<<" "<<vi<<" -1"<<endl;}
    }
  }
  cout<<work<<" "<<tests<<" "<<drops[0]<<" "<<drops[1]<<" "<<touched<<endl;
}
