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
  int charts, n, g;
  cin >> charts >> n >> g;
  vector<array<int, 6>> words(n);
  for (auto &w : words)
    for (auto &x : w)
      cin >> x;
  for (int t = 0; t < charts; t++) {
    U h;
    cin >> h;
    auto base = readrows();
    vector<Rows> groups(g);
    for (auto &r : groups)
      r = readrows();
    for (auto &w : words) {
      for (int j = 0; j <= 6; j++) {
        Rows rows = base;
        for (int i = 0; i < 6; i++)
          if (i != 6 - j) {
            auto &r = groups[w[i]];
            rows.insert(rows.end(), r.begin(), r.end());
          }
        cout << value(rows, h);
      }
      cout << " ";
    }
    cout << "\n";
  }
}
