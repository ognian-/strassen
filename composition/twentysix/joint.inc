int main(){
  cin>>width;
  for (auto &r : cost)
    for (auto &c : r)
      for (auto &v : c)
        cin >> v;
  assert(cin);
  vector<int> p{0, 1, 2, 3, 4, 5, 6, 7};
  do {
    lower(p);
    for (int j = 0; j < 8; j++) {
      for (int x : {8, 9}) {
        auto w = p;
        w.insert(w.begin() + j, x);
        lower(w);
      }
      if (p[j] == 5)
        break;
    }
  } while (next_permutation(p.begin(), p.end()));
  for (int i = 0; i < 2; i++) {
    if(width){assert(attempts[i]==403200);continue;}
    cout << attempts[i] << " " << bound[i];
    for (int x : witness[i])
      cout << " " << x;
    cout << endl;
  }
}
