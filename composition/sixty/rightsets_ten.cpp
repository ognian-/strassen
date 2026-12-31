// Ten binary columns. The bit-parallel row test extends LVI _sevenlabels.cpp.
// Each subsequent assignment is shared by every row reading the same address.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <iterator>
#include <unordered_map>
#include <vector>
using namespace std;
using B = uint64_t;
constexpr B ONES = 0x0101010101010101ULL;
constexpr int K = 10, WIDTH = 1 << K, W = WIDTH / 64;
int cnt(int x) { return popcount(unsigned(x)); }
struct Masks {
  B adj[WIDTH][W]{}, avoid[WIDTH][K + 1][W]{}, cover[WIDTH][W]{};
  Masks() {
    for (int s = 0; s < WIDTH; s++)
      for (int u = 0; u < WIDTH; u++) {
        B b = B(1) << (s & 63);
        if (!(s & u & ~(s << 1)))
          adj[u][s >> 6] |= b;
        if ((s & u) == u)
          cover[u][s >> 6] |= b;
        for (int k = cnt(s ^ u); k >= 0; k--)
          avoid[u][k][s >> 6] |= b;
      }
  }
} all;
struct Basis {
  B row[14] = {}, pivot[14] = {};
  int size = 0;
  B reduce(B x) const {
    for (int i = 0; i < size; i++)
      if (x & pivot[i])
        x ^= row[i];
    return x;
  }
  bool add(B x) {
    x = reduce(x);
    if (!x)
      return false;
    pivot[size] = x & -x;
    row[size++] = x;
    return true;
  }
};
// Each active row has seven bits and one padding bit. A rank-reducing
// elimination records an outer product of column flags and the chosen row.
int split(B s, B *L = nullptr, B *R = nullptr) {
  int k = 0;
  while (s) {
    int i = countr_zero(s);
    B u = (s >> (i & 7)) & ONES, v = (s >> (i & ~7)) & 127;
    if (L) {
      L[k] = u;
      R[k] = v;
    }
    s ^= u * v;
    ++k;
  }
  return k;
}
struct Reading {
  int sub;
  B value;
};
struct Search {
  int n, need[64] = {}, order[64][32]{}, row[64] = {};
  Basis basis;
  B kernel[16]{}, goal[64]{}, chosen[K]{};
  unordered_map<B, int> ranks;
  unordered_map<B, vector<B>> axes;
  vector<B> domain;
  vector<array<B, K>> answers;
  B labels = 0, nodes[K + 1]{}, wide = 0;
  int low(B x) {
    auto p = ranks.find(x);
    if (p != ranks.end())
      return p->second;
    int k = 8;
    for (B u : kernel)
      k = min(k, split(x ^ u));
    if (ranks.size() < 250000)
      ranks.emplace(x, k);
    return k;
  }
  void uniq(vector<B> &a) {
    sort(a.begin(), a.end());
    a.erase(unique(a.begin(), a.end()), a.end());
  }
  const vector<B> &axis(B x, int k) {
    auto p = axes.find(x);
    if (p != axes.end())
      return p->second;
    auto &A = axes[x];
    B L[8], R[8], u[128]{}, v[128]{};
    for (B z : kernel)
      if (split(x ^ z, L, R) == k) {
        int m = 1 << k;
        for (int i = 1; i < m; i++) {
          int j = countr_zero(unsigned(i));
          u[i] = u[i & (i - 1)] ^ L[j];
          v[i] = v[i & (i - 1)] ^ R[j];
        }
        for (int a = 1; a < m; a++)
          for (int b = 1; b < m; b++)
            if (cnt(a & b) & 1)
              A.push_back(basis.reduce(u[a] * v[b]));
      }
    uniq(A);
    return A;
  }
  // Rows are kept in increasing cardinality. A small intersection suffices
  // to branch. At the next level every other obligation is tested again.
  void solve(int depth, const Basis &A, const Reading *req) {
    nodes[depth]++;
    vector<B> choices[K];
    int best = -1;
    bool left = false;
    for (int h = 1; h < n; h++) {
      auto [s, x] = req[h];
      if (!s) {
        if (x)
          return;
        continue;
      }
      left = true;
      if (!A.reduce(x))
        return;
      int k = cnt(s);
      if (k > 7)
        continue;
      if (k >= 4 && best >= 0 && choices[best].size() <= 6)
        continue;
      int r = low(x);
      if (r > k)
        return;
      if (r < k)
        continue;
      const auto &U = axis(x, k);
      while (s) {
        int i = countr_zero(unsigned(s));
        s &= s - 1;
        auto &C = choices[i];
        if (C.empty())
          C = U;
        else {
          vector<B> D;
          set_intersection(C.begin(), C.end(), U.begin(), U.end(),
                           back_inserter(D));
          C.swap(D);
        }
        if (C.empty())
          return;
        if (best < 0 || C.size() < choices[best].size())
          best = i;
      }
    }
    if (!left) {
      assert(depth == K);
      array<B, K> Z;
      copy(chosen, chosen + K, Z.begin());
      sort(Z.begin(), Z.end());
      answers.push_back(Z);
      return;
    }
    if (best < 0) {
      ++wide;
      for (best = 0; best < K; best++)
        if (!chosen[best])
          break;
      assert(best < K);
      if (domain.empty()) {
        for (int y = 1; y < 256; y++) {
          B L = 0;
          for (int u = 0; u < 8; u++)
            L |= B((y >> u) & 1) << (8 * u);
          for (int z = 1; z < 128; z++)
            domain.push_back(basis.reduce(L * z));
        }
        uniq(domain);
      }
      choices[best] = domain;
    }
    Reading D[64]{};
    int bit = 1 << best;
    for (B z : choices[best]) {
      Basis child = A;
      if (!child.add(z))
        continue;
      int k = 1;
      for (int h = 1; h < n; h++)
        if (req[h].sub & bit)
          D[k++] = {req[h].sub ^ bit, req[h].value ^ z};
      for (int h = 1; h < n; h++)
        if (!(req[h].sub & bit))
          D[k++] = req[h];
      chosen[best] = z;
      solve(depth + 1, child, D);
      chosen[best] = 0;
    }
  }
  void visit(int d, int tie, int missed) {
    if (d == n) {
      ++labels;
      Reading S[64]{};
      for (int i = 1; i < n; i++)
        S[i] = {row[i], goal[i]};
      sort(S + 1, S + n,
           [](Reading a, Reading b) { return cnt(a.sub) < cnt(b.sub); });
      solve(0, basis, S);
      return;
    }
    for (int i = 0; i < W; i++) {
      B u = all.adj[tie][i];
      if (d * 2 == n)
        u &= all.cover[missed][i];
      for (int l = 0; l < d && u; l++) {
        int j = order[d][l];
        u &= all.avoid[row[j]][need[d + j]][i];
      }
      while (u) {
        int a = countr_zero(u) + 64 * i;
        u &= u - 1;
        for (int j = 0; j < d; j++)
          row[d + j] = a ^ row[j];
        visit(2 * d, tie & ~(a ^ (a << 1)), missed & ~a);
      }
    }
  }
  void run(int idx) {
    cin >> n;
    assert(n == 32 || n == 64);
    for (int i = 1; i < 16; i *= 2) {
      B p;
      cin >> p;
      bool good = basis.add(p);
      assert(good);
      for (int j = 0; j < i; j++)
        kernel[i + j] = p ^ kernel[j];
    }
    for (int i = 1; i < n; i++) {
      B x;
      cin >> x;
      goal[i] = basis.reduce(x);
      need[i] = low(goal[i]);
      assert(need[i] >= 1 && need[i] <= 7);
    }
    for (int d = 1; d < n; d *= 2) {
      for (int j = 0; j < d; j++)
        order[d][j] = j;
      sort(order[d], order[d] + d,
           [&](int a, int b) { return need[d + a] > need[d + b]; });
    }
    visit(1, WIDTH - 2, WIDTH - 1);
    sort(answers.begin(), answers.end());
    answers.erase(unique(answers.begin(), answers.end()), answers.end());
    cout << idx << " " << labels << " " << wide;
    for (B i : nodes)
      cout << " " << i;
    cout << " " << answers.size();
    for (auto &L : answers)
      for (B z : L)
        cout << " " << z;
    cout << endl;
  }
};
int main() {
  int i;
  while (cin >> i) {
    Search S;
    S.run(i);
  }
}
