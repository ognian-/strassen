#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main archived_rdic_main
#include "../twentythree/rdic.cpp"
#undef main
#pragma GCC diagnostic pop

// Same normalization, ordering and branch weights as the RDIC experiment.
// The 27th coordinate changes. All 26 old loop coordinates are preserved.
int main() {
  int n;
  cin >> n;
  vector<Rows> fixed(18);
  int weight[18] = {};
  for (int b = 0; b < 18; b++) {
    int m;
    cin >> m;
    fixed[b].resize(m);
    for (auto &x : fixed[b]) {
      cin >> x.a >> x.b >> x.c;
      weight[b] += (x.a | x.b | x.c) != 0;
    }
  }
  while (n--) {
    vector<Rows> extended(18);
    for (int b = 0; b < 18; b++)
      for (Row r : fixed[b]) {
        int x;
        cin >> x;
        r.a |= U(x & 1) << 26;
        r.b |= U((x >> 1) & 1) << 26;
        r.c |= U((x >> 2) & 1) << 26;
        if (r.a | r.b | r.c)
          extended[b].push_back(r);
      }
    Cuts flags[6];
    for (int i = 0; i < 6; i++)
      for (int h = 0; h < 6; h++) {
        Rows a = extended[i];
        a.insert(a.end(), extended[6 + h].begin(), extended[6 + h].end());
        flags[i][h] = lifted(a);
        for (int k = 0; k < 6; k++) {
          Rows b = a;
          b.insert(b.end(), extended[12 + k].begin(), extended[12 + k].end());
          flags[i][6 + h * 6 + k] = lifted(b);
        }
      }
    for (int i = 0; i < 6; i++)
      for (int j = 0; j < 6; j++)
        if (i != j) {
          int total = 0;
          for (int h = 0; h < 6; h++)
            for (int k = 0; k < 6; k++)
              total +=
                  weight[6 + h] * price(flags[i][h], flags[j][6 + h * 6 + k]);
          cout << total << " ";
        }
    cout << "\n";
  }
}
