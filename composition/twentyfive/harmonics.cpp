// Degree-d Walsh data are equivalent to conditioning any d insertions.
// Refine by the previous partition at every child. Current output is
// compared only at the given history, never inserted into that recurrence.
#include "charts.hpp"
using namespace digits;
using List = vector<int>;
using Feature = array<int, 15>;
void solve(const Grid &g, int d, int j) {
  int n = 2 * P * N;
  vector<Z> base(n), obs(n);
  for (int i = 0; i < n; i++)
    base[i] = obs[i] = g[i % N][i / N][d];
  for (int b = 1; b < N; b *= 2)
    for (int i = 0; i < n; i++)
      base[i] += base[i | b];
  // At a bit already present, the two children coincide. Iterate in
  // ascending order so all true insertions still use the old child value.
  List ix(n), ids(n), current(n);
  for (int i = 0; i < n; i++)
    ix[i] = i;
  sort(ix.begin(), ix.end(), [&](int a, int b) {
    return obs[a] < obs[b] || (obs[a] == obs[b] && a < b);
  });
  int count = 0;
  for (int k = 0; k < n; k++) {
    if (k == 0 || obs[ix[k - 1]] != obs[ix[k]])
      count++;
    current[ix[k]] = count - 1;
  }
  sort(ix.begin(), ix.end(), [&](int a, int b) {
    return base[a] < base[b] || (base[a] == base[b] && a < b);
  });
  int bcount = 0;
  for (int k = 0; k < n; k++) {
    if (k == 0 || base[ix[k - 1]] != base[ix[k]])
      bcount++;
    ids[ix[k]] = bcount - 1;
  }
  vector<List> layers;
  vector<Feature> data(n);
  List before = current, prior(n), local(n);
  for (int l = 0; l <= 14; l++) {
    layers.push_back(ids);
    // current and low-order data
    for (int k = 0; k < n; k++)
      ix[k] = k;
    sort(ix.begin(), ix.end(), [&](int a, int b) {
      if (ids[a] != ids[b])
        return ids[a] < ids[b];
      if (current[a] != current[b])
        return current[a] < current[b];
      return a < b;
    });
    int total = 0;
    array<int, 2 * P> groups{};
    for (int k = 0; k < n; k++) {
      int a = ix[k], b = ix[k ? k - 1 : k];
      bool fresh = !k || ids[a] != ids[b] || current[a] != current[b];
      if (fresh)
        total++;
      if (fresh || a / N != b / N)
        groups[a / N]++;
      prior[a] = total - 1;
    }
    auto mode = [&](int x, int y) {
      int a = x, b = y, s = 0;
      for (int h = l; h > 0; h--) {
        int k = 1;
        while (k < N && layers[h - 1][a | k] == layers[h - 1][b | k])
          k *= 2;
        assert(k < N);
        s |= k;
        a |= k;
        b |= k;
      }
      assert(base[a] != base[b] && __builtin_popcount(s) == l);
      cout << " " << x << " " << y << " " << s << " " << base[a] << " "
           << base[b];
    };
    cout << j << " " << d + 2 << " " << l << " " << bcount << " " << total;
    for (int h : groups)
      cout << " " << h;
    for (int same = 0; same < 2; same++) {
      fill(local.begin(), local.end(), -1);
      bool found = false;
      for (int x = 0; x < n; x++) {
        int &y = local[before[x]];
        if (y < 0 || (same && x / N != y / N))
          y = x;
        else if (prior[x] != prior[y]) {
          mode(y, x);
          found = true;
          break;
        }
      }
      if (!found)
        cout << " -1 -1 -1 0 0";
    }
    cout << "\n";
    if (l == 14)
      break;
    before.swap(prior);
    for (int x = 0; x < n; x++) {
      data[x][0] = ids[x];
      for (int i = 0; i < 14; i++)
        data[x][i + 1] = ids[x | (1 << i)];
    }
    sort(ix.begin(), ix.end(), [&](int a, int b) { return data[a] < data[b]; });
    int next = 0;
    for (int k = 0; k < n; k++) {
      if (k == 0 || data[ix[k]] != data[ix[k - 1]])
        next++;
      prior[ix[k]] = next - 1;
    }
    if (next == bcount)
      break;
    ids.swap(prior);
    bcount = next;
  }
}
int main() {
  Charts c;
  for (int j = 0; j < (int)c.menus.size(); j++) {
    Grid g = c.read(j);
    for (int d = 0; d < 2; d++)
      solve(g, d, j);
  }
}
