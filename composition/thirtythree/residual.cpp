// Remove the three named physical products before projecting the remaining
// basis directions. All operations here are over the binary field.
#define XXIII_CHECK_SPAN
#include "../twentythree/replay.cpp"
bool deficient(const Space &q) {
  std::vector<Matrix> piv;
  for (auto m : q.inside()) {
    m = reduce(m, piv);
    if (m) {
      piv.push_back(m);
      std::sort(piv.rbegin(), piv.rend());
    }
  }
  return int(piv.size()) < q.rank();
}

int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &u : t)
      std::cin >> u;
  U m, u, v[7];
  int s;
  while (std::cin >> m >> s >> u) {
    Tensor t;
    for (int i = 0; i < 23; i++)
      if (m >> i & 1)
        t.push_back(a[i]);
    t = project(t, s, u);
    for (auto &x : v)
      std::cin >> x;
    int n, k, h, j, used = 0;
    U y, z;
    std::cin >> n >> k >> h >> y >> j >> z;
    for (int i = 0; i < n; ++i) {
      if (i)
        std::cin >> k >> y >> z;
      Term r;
      r[s] = v[k];
      r[h] = y;
      r[j] = z;
      t.push_back(r);
      used |= 1 << k;
    }
    std::cout << m;
    int budget = 11 - n;
    for (int side : {h, j}) {
      std::set<U> labels;
      for (auto q : t)
        if (q[side])
          labels.insert(q[side]);
#ifdef ALL_SUPPLIERS
      if(side==h || ALL_SUPPLIERS+0==2)for(U x=1;x<512;x++)labels.insert(x);
#endif
      for (auto b : labels) {
        int mask = 0;
        for (int l = 0; l < 7; l++)
          if (!(used >> l & 1)) {
            Tensor w = project(project(t, s, v[l]), side, b);
            if (cover(w) <= budget)
              continue;
            for (int i = 0; i < 3; i++) {
              Space q(w, i);
              int r = q.rank();
              if (r > budget || (r == budget && r >= 6 && deficient(q)) ||
                  (r >= 7 && r < budget && r + 3 >= budget &&
                   rejects(q, budget))) {
                mask |= 1 << l;
                break;
              }
            }
          }
        std::cout << " " << side << " " << b << " " << mask;
      }
    }
    std::cout << std::endl;
  }
}
