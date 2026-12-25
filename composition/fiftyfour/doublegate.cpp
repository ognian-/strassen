// An affine XOR plus one vector-valued product of label indicators.
// For a prescribed mask, pay the most expensive occupied ordering.
#include <algorithm>
#include <array>
#include <bit>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
string alphabet = "bdefhkomailgjn";
struct Node {
  int n = 0, key = 0;
  vector<int> c;
  vector<string> orders;
};
int w[14], field[14], at[4][64], u, v, delta;
int count1[14][64];
long long cases[15];
vector<Node> data0[14];
vector<int> words;
vector<array<int, 3>> edges;
int occupied;
int norm(int a, int b) { return popcount(unsigned(a ^ b)); }
int code(int mask) {
  int t = 0;
  for (unsigned r = mask; r; r &= r - 1)
    t ^= field[countr_zero(r)];
  return (mask & (1 << u)) && (mask & (1 << v)) ? t ^ delta : t;
}
bool works() {
  int T[64][32];
  for (auto &R : T)
    fill(R, R + 32, -1);
  vector<int> P;
  for (int m : words)
    P.push_back(code(m));
  for (auto [i, j, k] : edges) {
    int &z = T[P[i]][j];
    if (z >= 0 && z != P[k])
      return false;
    z = P[k];
  }
  return true;
}
bool dfs(int q, int nonzero) {
  cases[q]++;
  if (q == 14) {
    ++occupied;
    return works();
  }
  // The six common first labels are distinct and have weight at most
  // one. Fix an order on their occupied cells by renaming the bits.
  for (int x = 0; x < (q < 6 ? 2 : 64); x++) {
    int t = q < 6 ? (x ? (1 << nonzero) : 0) : x;
    if (q < 6 && !t && find(field, field + q, 0) != field + q)
      continue;
    field[q] = t;
    w[q] = popcount(unsigned(t));
    int a = 0;
    for (const auto &r : data0[q]) {
      int s = 0, cost = 0;
      for (int i : r.c) {
        s ^= field[i];
        cost += w[i];
      }
      if ((r.key & (1 << u)) && (r.key & (1 << v))) {
        s ^= delta;
        int f = -7;
        for (const auto &perm : r.orders) {
          int last = perm.find(alphabet[u]) > perm.find(alphabet[v]) ? u : v;
          f = max(f, norm(field[last], delta) - w[last]);
        }
        cost += f;
      }
      int d = int(r.c.size()), old = at[d][s], p = r.n;
      if (old + p > 2 || (cost > 3 && old + p > 1))
        break;
      count1[q][a++] = d * 512 + s * 8 + (cost > 3 ? 3 : p);
      at[d][s] += cost > 3 ? 3 : p;
    }
    if (a == int(data0[q].size()) && dfs(q + 1, nonzero + (q < 6 && x)))
      return true;
    while (a) {
      int z = count1[q][--a];
      at[z >> 9][(z >> 3) & 63] -= z & 7;
    }
  }
  return false;
}
int main() {
  int n, m;
  cin >> n;
  while (n--) {
    Node a;
    string s;
    cin >> s >> a.n >> m;
    for (char j : s) {
      int t = int(alphabet.find(j));
      a.c.push_back(t);
      a.key |= 1 << t;
    }
    while (m--) {
      string w;
      cin >> w;
      a.orders.push_back(w);
    }
    data0[*max_element(a.c.begin(), a.c.end())].push_back(a);
  }
  cin >> n >> m;
  words.resize(n);
  for (int &w : words)
    cin >> w;
  edges.resize(m);
  for (auto &t : edges)
    cin >> t[0] >> t[1] >> t[2];
  for (u = 0; u < 11; u++)
    for (v = u + 1; v < 11; v++) {
      fill(cases, cases + 15, 0);
      occupied = 0;
      for (delta = 1; delta < 64; delta++) {
        if (dfs(0, 0)) {
          cout << "solution " << u << " " << v << " " << delta;
          for (int i : field)
            cout << " " << i;
          cout << endl;
          return 0;
        }
      }
      cout << u << " " << v;
      for (auto i : cases)
        cout << " " << i;
      cout << endl;
    }
}
