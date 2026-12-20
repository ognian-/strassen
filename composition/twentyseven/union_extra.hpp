namespace {
// A state indexed by a mask class r and a source representative k may also
// serve further sources on *some* member masks. No splitting of the
// deterministic transition r,k -> t[m|b], rep[t[m|b]][k] is permitted.
using Labels = array<int, P>;
struct Overlay {
  vector<int> t, ids, totals;
  vector<Labels> groups, rep;
  const Rules &rules;
  Overlay(const Rules &a) : t(N), totals(N), groups(N), rep(N), rules(a) {
    for (int m = 0; m < N; m++) {
      cin >> t[m];
      totals[t[m]]++;
      if (t[m] == m) {
        ids.push_back(m);
        for (int k = 0; k < P; k++) {
          cin >> groups[m][k];
          rep[m][k] = pick(groups[m][k]);
        }
      }
    }
  }
  bool validate() {
    vector<Labels> carries(N);
    vector<Labels> left(N), right(N);
    for (int m = 0; m < N; m++) {
      int r = t[m];
      for (int k = 0; k < P; k++)
        carries[m][rep[r][k]] |= 1 << k;
      for (int k = 0; k < P; k++)
        if (int z = carries[m][k]) {
          for (int v = z; v; v &= v - 1) {
            int i = pick(v);
            left[r][k] |= rules[m].one >> (2 * i) & 3;
            right[r][k] |= rules[m].two >> (2 * i) & 3;
          }
          if (left[r][k] & right[r][k])
            return false;
          for (int b = 1; b < N; b *= 2)
            if (!(m & b))
              carries[m | b][rep[t[m | b]][k]] |= z;
        }
    }
    return true;
  }
  struct Plan {
    int i, j;
    vector<int> merge;
  };
  void optimize() {
    vector<Plan> plans;
    for (int i = 0; i < P; i++)
      for (int j = 0; j < P; j++)
        if (i != j) {
          vector<int> left(N), right(N), allleft(N), allright(N);
          for (int m = 0; m < N; m++) {
            int r = t[m];
            if (rep[r][i] == rep[r][j])
              continue;
            for (int v = groups[r][i]; v; v &= v - 1) {
              left[m] |= rules[m].one >> (2 * pick(v)) & 3;
              right[m] |= rules[m].two >> (2 * pick(v)) & 3;
            }
            for (int v = groups[r][j]; v; v &= v - 1) {
              allleft[r] |= rules[m].one >> (2 * pick(v)) & 3;
              allright[r] |= rules[m].two >> (2 * pick(v)) & 3;
            }
          }
          set<vector<int>> seen;
          for (int pref = 0; pref < 8; pref++) {
            vector<int> ok(N, 1), sat(N);
            for (int m = N - 1; m >= 0; m--) {
              int r = t[m];
              if (rep[r][i] == rep[r][j])
                continue;
              int tie = pref ^ ((pref & 4) && (r & B) ? 3 : 0);
              int x = allleft[r] | (tie & ~allright[r]);
              if ((x & right[m]) | (~x & left[m]))
                ok[m] = 0;
              for (int b = 1; b < N && ok[m]; b *= 2)
                ok[m] &= ok[m | b];
              sat[r] += ok[m];
            }
            vector<int> z;
            for (int r : ids)
              if (sat[r] == totals[r])
                z.push_back(r);
            if (!z.empty() && seen.insert(z).second)
              plans.push_back({i, j, z});
          }
        }
    stable_sort(plans.begin(), plans.end(), [](auto &x, auto &y) {
      return x.merge.size() > y.merge.size();
    });
    int trials = 0, applied = 0;
    for (auto &p : plans) {
      auto old = rep;
      bool changed = false;
      for (int r : p.merge)
        if (rep[r][p.i] == pick(groups[r][p.i]) &&
            rep[r][p.j] == pick(groups[r][p.j])) {
          int u = rep[r][p.i], v = rep[r][p.j];
          for (int &k : rep[r])
            if (k == u)
              k = v;
          changed = true;
        }
      if (changed) {
        trials++;
        if (validate())
          applied++;
        else
          rep.swap(old);
      }
    }
    assert(validate());
    cout << plans.size() << " " << trials << " " << applied;
    for (int r : ids)
      for (int k = 0; k < P; k++)
        if (k == pick(groups[r][k]) && rep[r][k] != k)
          cout << " " << r << " " << k << " " << rep[r][k];
    cout << "\n";
  }
};
// q = 0 or 4 anchors an optional joint state covering X and Z. Whenever
// it exists all its q-insertion images must have such a state too.
void eight(Engine &e) {
  constexpr int X = 1, Y = 4, Z = 512;
  vector<vector<int>> blocks;
  auto conflict = [&](int m, int i, int n, int j) {
    auto g = e.graph2(m, n);
    for (int k = i; k; k &= k - 1)
      if (g[pick(k)] & j)
        return true;
    return false;
  };
  auto witnesses = [&](int s) {
    for (int p = 0; p < 8; p++)
      for (int r = 0; r < 7; r++) {
        auto mask = [&](int q) { return s + p + 16 * q + 256 * r; };
        vector<int> cell;
        for (int q : {0, 1, 2, 3, 4, 5, 6, 8, 9, 12, 13})
          cell.push_back(mask(q));
        blocks.push_back(cell);
        for (int type = 0; type < 3; type++) {
          vector<pair<int, int>> v;
          for (int q : {2, 3, 6})
            for (int g : {X, Y})
              v.emplace_back(mask(q), g);
          for (int q : {0, 4}) {
            for (int g : {X, Y})
              v.emplace_back(mask(q), g);
            v.emplace_back(mask(q + 1), Y);
            if (type == 2 || (type == 1 && q == 4)) {
              for (int d : {1, 8, 9})
                v.emplace_back(mask(q + d), X | Z);
            } else {
              v.emplace_back(mask(q), Z);
              v.emplace_back(mask(q + 1), X);
              v.emplace_back(mask(q + 8), Z);
            }
          }
          assert(v.size() == 18);
          int special = 0;
          for (auto [m, i] : v)
            for (auto [n, j] : v)
              if (make_pair(m, i) < make_pair(n, j)) {
                if (m == n && i == X && j == Z) {
                  special++;
                  continue;
                }
                assert(conflict(m, i, n, j));
              }
          assert(special == 2 - type);
        }
      }
    vector<int> residual;
    for (int q : {0, 1, 4, 8, 5, 9, 12, 13})
      residual.push_back(s + 16 * q + 7 * 256);
    blocks.push_back(residual);
    for (int m : residual)
      for (int i : {X, Z}) {
        int x = 0;
        for (int n : residual)
          for (int j : {X, Z})
            x = 2 * x + conflict(m, i, n, j);
        cout << x << " ";
      }
  };
  witnesses(A);
  witnesses(B);
  long long separated = 0;
  for (int i = 0; i < int(blocks.size()); i++)
    for (int j = 0; j < i; j++)
      for (int m : blocks[i])
        for (int n : blocks[j]) {
          assert(e.clash(m, n));
          separated++;
        }
  cout << separated << "\n";
}
} // namespace
