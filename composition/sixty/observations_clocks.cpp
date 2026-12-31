// LVI class body extension. Distinguish each individual first loss after a legal seat.
// The low/high continuation tables now range over the five terminal subclasses
// following that particular loss, including the option not to retire again.
    guard=0;
    vector<int> prev{0};
    for(int t=0;t<n;t++){
      vector<int> next;
      for(auto z:legal(t,{2})){
        int back=Loc{z.p&~1,z.x&~1}.id(h);
        if(!binary_search(prev.begin(),prev.end(),back))continue;
        int out=t+1<n?z.shift(mask[t+1]).id(h):0;
        next.push_back(out);
        cout<<t<<" "<<back<<" "<<z.id(h)<<" "<<out;
        int F=mask[t]^(z.p|z.x);
        vector<int>L;
        if(wt(F)<initial[2])L.push_back(0);
        for(int p=F;p;p&=p-1)L.push_back(p&-p);
        cout<<" "<<2*L.size();
        for(int c=0;c<2;c++)for(int l:L){
          int forced=l&(c==0?~A[t]:A[t]);
          V price=choose(t,{1,c},{z.p,l,z.x},0,true,forced);
          cout<<" "<<c<<" "<<l<<" "<<price.m<<" "<<(unsigned)price.M<<" "<<price.n<<" "<<(unsigned)price.N;
        }
        cout<<"\n";
      }
      sort(next.begin(),next.end());
      prev.swap(next);
    }
    cout<<"END\n"<<flush;
