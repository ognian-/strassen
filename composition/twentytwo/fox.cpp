// Reuse the XIX modular rank test, with a rectangular panel and no worker pool.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main unused_legacy_driver
#include "../nineteen/pencil.cpp"
#undef main
#pragma GCC diagnostic pop
int main() {
  int n, m;
  cin >> n >> m;
  int matrices[13][6][6];
  for (auto &row : matrices)
    for (int j = 0; j < 6; j++)
      for (int k = j; k < 6; k++) {
        cin >> row[j][k];
        row[k][j] = row[j][k];
      }
  for (int j = 1; j < prime; j++)
    inverses[j] =
        (j == 1)
            ? 1
            : prime - int((long long)(prime / j) * inverses[prime % j] % prime);
  auto read = [](auto &matrices) {
    int u[6];
    for (auto &v : u)
      cin >> v;
    Image im;
    for (int k = 0; k < 6; k++)
      for (int i = 0; i < 13; i++)
        for (int j = 0; j < 6; j++)
          im.col[k][i] += matrices[i][k][j] * u[j];
    for (auto &col : im.col)
      for (auto x : col)
        assert(abs(x) < prime);
    assert(rank_mod(im, im, 6) == 6);
    return im;
  };
  vector<Image> panel;
  for (int j = 0; j < m; j++)
    panel.push_back(read(matrices));
  for (int i = 0; i < n; i++) {
    auto a = read(matrices);
    for (int j = 0; j < m; j++)
      if (rank_mod(a, panel[j], 11) < 11)
        cout << i << " " << j << "\n";
  }
  return cin.fail();
}
