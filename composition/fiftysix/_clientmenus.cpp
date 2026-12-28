// Prepend the count bucket generation through goods() from LV.
// One machine bit per subset of the six active games.
struct Menu {
  int u = -1;
  code C{};
};
Menu routes[3][11][2][2][3][64];
vector<int> candidates[3];
void serve(int u, code C, int a, int adaptive) {
  // A constant report is free of installation obligations. Mask
  // 1023 cannot be used as a legal second command at these sizes.
  if (!a && u != 1023)
    return;
  if (a == 2) {
    // All answer bits are in the first report. The later count is empty.
    if (adaptive || !u)
      return;
    flags z = ALL;
    for (int j : C)
      if (j)
        z &= feasible[j][0];
    while (z) {
      int i = countr_zero(z);
      if (routes[0][0][0][0][2][i].u < 0) {
        for (auto &h : routes)
          for (auto &q : h)
            for (auto &f : q)
              for (auto &r : f)
                r[2][i] = {u, C};
      }
      z &= z - 1;
    }
    return;
  }

  flags universal[11][4]{};
  flags success[MAX][4]{};
  for (int v : candidates[a]) {
    flags z[4] = {ALL, ALL, ALL, ALL};
    for (int j = 0; j < 4; j++)
      if (C[j])
        z[j * adaptive] &= feasible[C[j]][v];
    for (int b : above[v])
      for (int j = 0; j < 4; j++)
        success[b][j] |= z[j];
    for (int q = 0; q < 11; q++)
      if (!v || (q && v == (1 << (q - 1))))
        for (int j = 0; j < 4; j++)
          universal[q][j] |= z[j];
  }
  for (int q = 0; q < 11; q++) {
    flags common = ALL;
    for (int j = 0; j < 4; j++)
      common &= universal[q][j];
    flags ok = ALL;
    for (int h = 0; h < 3; h++) {
      for (int i = 0; i < nloss[h]; i++)
        for (int j = 0; j < 4; j++)
          ok &= success[lost[h][q][i]][j];
      for (int f = 0; f < 2; f++) {
        flags y = f ? ok : common;
        while (y) {
          int j = countr_zero(y);
          auto &r = routes[h][q][f][adaptive][a][j];
          if (r.u == -1)
            r = {u, C};
          y &= y - 1;
        }
      }
    }
  }
}
int main() {
  input();
  prepare();
  for (int v = 0; v < NS; v++) {
    if (cap[v] <= 3)
      candidates[0].push_back(v);
    if (cap[v] <= 1)
      candidates[1].push_back(v);
  }
  for (int u = 0; u < NS; u++) {
    int n = min(6, bits(u) + 1);
    goods(u, n);
    for (auto C : partitions[n]) {
      int a = C[2] ? 2 : C[1] ? 1 : 0;
      for (int j = 0; j < 2; j++)
        serve(u, C, a, j);
    }
  }
  for (auto &h : routes)
    for (auto &q : h)
      for (auto &f : q)
        for (auto &b : f)
          for (auto &w : b)
            for (auto &r : w) {
              cout << r.u;
              for (int x : r.C)
                cout << " " << x;
              cout << "\n";
            }
}
