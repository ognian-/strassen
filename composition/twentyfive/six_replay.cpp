#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main archived_rdic_main
#include "../twentythree/rdic.cpp"
#undef main
#pragma GCC diagnostic pop

// Different elimination order. Work on the actual 43 or 44 coordinates,
// never in the 21-coordinate unit quotient.
Rows readrows() {
  int n;
  cin >> n;
  Rows r(n);
  for (auto &v : r)
    cin >> v.a >> v.b >> v.c;
  return r;
}
int value(const Rows &r, U target) {
  Flag f = lifted(r);
  U piv[46] = {};
  int k = 0;
  for (int d = 0; d < 3; d++) {
    while (k < f.ranks[d]) {
      U a = f.basis[k++];
      piv[__builtin_ctzll(a)] = a;
    }
    U v = target;
    while (v && piv[__builtin_ctzll(v)])
      v ^= piv[__builtin_ctzll(v)];
    if (!v)
      return d + 1;
  }
  return 4;
}
int main() {
  int d, n, k;
  cin >> d >> n >> k;
  U total = 0;
  for (int s = 0; s < k; s++) {
    U h;
    cin >> h;
    auto base = readrows();
    vector<Rows> a(n);
    for (auto &r : a)
      r = readrows();
    int sz;
    cin >> sz;
    long long count[5] = {};
    for (int z = 0; z < sz; z++) {
      int labels[6];
      for (int &x : labels)
        cin >> x;
      int minvalue = 4;
      for (int omit = -1; omit < 6; omit++) {
        Rows r = base;
        for (int i = 0; i < 6; i++)
          if (i != omit) {
            auto &b = a[labels[i]];
            r.insert(r.end(), b.begin(), b.end());
          }
        int j = value(r, h);
        if (omit < 0)
          assert(j == d);
        else {
          assert(j > d);
          minvalue = min(minvalue, j);
        }
        total++;
      }
      count[minvalue]++;
    }
    cout << count[3] << " " << count[4] << "\n";
  }
  cout << total << "\n";
}
