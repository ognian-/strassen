// Power basis entries of z and its pair products arrive with common
// denominators.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using I = long long;
using Five = array<int, 5>;
int deg, t[7], id[7];
I z[7][6], zz[7][7][6];
vector<Five> sets;
vector<pair<Five, Five>> alignments;
struct V {
  int x, a, b;
  I value(int k) const { return z[a][k] - z[b][k]; }
  I times(const V &y, int k) const {
    return zz[a][y.a][k] - zz[a][y.b][k] - zz[b][y.a][k] + zz[b][y.b][k];
  }
  bool live() const {
    for (int j = 0; j < deg; j++)
      if (value(j))
        return true;
    return x;
  }
};
V sub(int a, int b) { return {t[a] - t[b], a, b}; }
bool spans(V u, V v) {
  for (int i = 0; i < deg; i++)
    if (u.x * v.value(i) != v.x * u.value(i))
      return true;
  return false;
}
bool legal() {
  for (auto &s : sets) {
    V a = {0, 0, 0};
    bool found = false;
    for (int j = 1; j < 5; j++) {
      V u = sub(s[j], s[0]);
      if (!a.live())
        a = u;
      else if (spans(a, u)) {
        found = true;
        break;
      }
    }
    if (!found)
      return false;
  }
  return true;
}
bool pass() {
  for (auto &[x, y] : alignments) {
    V u[5], d[5];
    int w = -1, b = -1;
    for (int i = 0; i < 5; i++) {
      int a = id[x[i]], c = id[y[i]];
      u[i] = sub(a, id[x[0]]);
      d[i] = sub(c, a);
      if (!d[i].live())
        continue;
      if (w < 0)
        w = i;
      else if (spans(d[w], d[i]))
        b = i;
    }
    if (w == -1)
      continue;
    bool independent = false;
    if (b < 0) {
      // Expand [1,t,z,D] on any four of the five rows.
      for (int omit = 0; omit < 5 && !independent; omit++)
        for (int k = 0; k < deg && !independent; k++) {
          I det = 0;
          for (int l = 0; l < 5; l++)
            if (l != omit) {
              int r[3], n = 0;
              for (int i = 0; i < 5; i++)
                if (i != l && i != omit)
                  r[n++] = i;
              int i = r[0], j = r[1], h = r[2];
              auto f = [&](int a) {
                return d[w].x ? d[l].x * u[a].value(k) : u[a].times(d[l], k);
              };
              I term = (u[j].x - u[i].x) * (f(h) - f(i)) -
                       (u[h].x - u[i].x) * (f(j) - f(i));
              det += ((l - (l > omit)) % 2) ? -term : term;
            }
          independent = det != 0;
        }
    } else {
      // Expand [1,t,Dt,z,Dz] in the last two columns.
      for (int k = 0; k < deg && !independent; k++) {
        I det = 0;
        for (int a = 0; a < 5; a++)
          for (int c = a + 1; c < 5; c++) {
            int r[3], n = 0;
            for (int i = 0; i < 5; i++)
              if (i != a && i != c)
                r[n++] = i;
            int i = r[0], j = r[1], h = r[2];
            I p = (u[j].x - u[i].x) * (d[h].x - d[i].x) -
                  (u[h].x - u[i].x) * (d[j].x - d[i].x);
            I term = p * (u[a].times(d[c], k) - u[c].times(d[a], k));
            det += ((a + c) % 2) ? -term : term;
          }
        independent = det != 0;
      }
    }
    if (!independent)
      return false;
  }
  return true;
}
int main() {
  for (int i = 0; i < 7; i++)
    for (int j = i + 1; j < 7; j++) {
      Five f;
      int k = 0;
      for (int l = 0; l < 7; l++)
        if (l != i && l != j)
          f[k++] = l;
      sets.push_back(f);
    }
  for (int diff : {2, 3, 1, 5, 4})
    for (auto i : sets)
      for (auto j : sets)
        if (i < j && inner_product(i.begin(), i.end(), j.begin(), 0, plus<>(),
                                   not_equal_to<>()) == diff)
          alignments.push_back({i, j});
  assert(alignments.size() == 210);
  long long trials = 0, passed = 0;
  while (cin >> deg) {
    assert(deg >= 1 && deg <= 6);
    for (int &a : id)
      cin >> a;
    for (int &a : t)
      cin >> a;
    for (auto &row : z)
      for (int k = 0; k < deg; k++)
        cin >> row[k];
    for (auto &line : zz)
      for (auto &row : line)
        for (int k = 0; k < deg; k++)
          cin >> row[k];
    assert(cin);
    if (!legal())
      continue;
    trials++;
    do {
      if (lexicographical_compare(id, id + 7, rbegin(id), rend(id)))
        continue;
      passed++;
      if (pass()) {
        for (auto v : id)
          cerr << v << " ";
        cerr << endl;
        return 1;
      }
    } while (next_permutation(id, id + 7));
  }
  cout << trials << " " << passed << endl;
}
