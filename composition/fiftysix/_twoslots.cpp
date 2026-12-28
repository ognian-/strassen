#include "../fiftyfour/_xorcost.hpp"
// Between two products with non-unit inputs grant unlimited workspace.
// Shared keeps a free starting form, then uses support components and
// exhaustively rules out helper counts below the separation threshold.
map<__uint128_t, int> hits;
int shared(int start, vector<int> demands, int maxhelp) {
  sort(demands.begin(), demands.end());
  demands.erase(unique(demands.begin(), demands.end()), demands.end());
  __uint128_t key = start;
  for (int u : demands)
    if (u != start) key = key * 512 + u;
  if (start) key |= __uint128_t(1) << 100;
  if (auto p = hits.find(key); p != hits.end()) return p->second;
  Table T;
  for (int j = 0; j < 9; j++) T.push(1 << j);
  if (start) T.push(start);
  for (int u : demands)
    if (u != start) T.want[T.n++] = u;
  assert(T.n <= 9);
  int lower = 100;
  for (int k = 0; k < (start ? 1 << T.n : 1); k++) {
    int comp[16], nc = 0, steps = 0;
    // Treat the free input as one extra independent coordinate. Every
    // demanded value has just two lifts when the extra input is present.
    for (int i = 0; i < T.n; i++) {
      int a = T.want[i] ^ (k >> i & 1 ? (start | 512) : 0);
      for (int j = nc - 1; j >= 0; j--)
        if (a & comp[j]) {
          a |= comp[j];
          comp[j] = comp[--nc];
        }
      comp[nc++] = a;
    }
    for (int i = 0; i < nc; i++) steps += popcount(unsigned(comp[i])) - 1;
    lower = min(lower, steps);
  }
  if (lower >= T.n + maxhelp) {
    hits.emplace(key, lower);
    return lower;
  }
  int count = T.n;
  int base = T.used;
  for (int i = 0; i < maxhelp; i++) {
    if (count < lower) {
      count++;
      continue;
    }
    if (T.search(i)) break;
    count++;
    T.shrink(base);
  }
  hits.emplace(key, count);
  return count;
}
struct BestPrice {
  int N = 0, K = 0, A[2][16] = {}, B[2][16] = {}, F[2] = {},
      In[16][16][256] = {}, C[16][16][256] = {}, val[1 << 15][11];
  int prefix[16][256] = {}, AO[16] = {}, BO[16] = {};
  void build(int d) {
    for (int i = 0; i < 15; i++) {
      int x, y, z;
      cin >> x >> y >> z;
      if (!has_single_bit(unsigned(x)) && !has_single_bit(unsigned(y))) {
        ++N;
        AO[N] = z;
        A[0][N] = x;
        A[1][N] = y;
      } else {
        BO[K] = z;
        if (!has_single_bit(unsigned(x))) {
          B[0][K] = x;
          F[0] |= 1 << K;
        }
        if (!has_single_bit(unsigned(y))) {
          B[1][K] = y;
          F[1] |= 1 << K;
        }
        K++;
      }
    }
    assert(K <= 8 && N <= 10 && K + N == 15);
    // In[i][j][k] charges the input circuit from double product i
    // through single products k to double product j. Zero is a boundary.
    for (int i = 0; i <= N; i++)
      for (int j = 0; j <= N; j++)
        if (!i || i != j) {
          int costs[2][2][256] = {};
          for (int l = 0; l < 2; l++)
            for (int b = 0; b < 2; b++)
              for (int k = F[l]; k >= 0; k = k ? ((k - 1) & F[l]) : -1) {
                vector<int> demand;
                if (j) demand.push_back(A[l][j]);
                for (int p = k; p; p &= p - 1)
                  demand.push_back(B[l][countr_zero(unsigned(p))]);
                costs[l][b][k] = shared(b ? A[l][i] : 0, demand, d);
              }
          for (int k = 0; k < 1 << K; k++) {
            int a = costs[0][1][k & F[0]] + costs[1][0][k & F[1]];
            int b = costs[0][0][k & F[0]] + costs[1][1][k & F[1]];
            In[i][j][k] = min(a, b);
          }
        }

    int indi[256] = {}, indo[256] = {};
    for (int k = 1; k < 1 << K; k++) {
      int u = countr_zero(unsigned(k)), rest = k & (k - 1);
      indi[k] = indi[rest] + max(0, popcount(unsigned(B[0][u] | B[1][u])) - 1);
      indo[k] = indo[rest] + popcount(unsigned(BO[u])) - 1;
    }
    int out[16][256] = {};
    for (int i = 0; i <= N; i++)
      for (int k = 0; k < 1 << K; k++) {
        vector<int> dest;
        if (i && !has_single_bit(unsigned(AO[i]))) dest.push_back(AO[i]);
        for (int p = k; p; p &= p - 1)
          if (!has_single_bit(unsigned(BO[countr_zero(unsigned(p))])))
            dest.push_back(BO[countr_zero(unsigned(p))]);
        out[i][k] = shared(0, dest, d);
      }
    // A block ends when no output combination survives to the next
    // product. The second product in a block clears every input register.
    for (int i = 0; i <= N; i++)
      for (int k = 0; k < 1 << K; k++) {
        int pre = 1000;
        // Either the first shared block includes the double product ...
        if (i)
          for (int p = k; p; p &= p - 1)
            pre = min(pre, In[i][0][p & -p] + indi[k ^ (p & -p)] + out[i][k]);
        // ... or it comes after earlier products already drained.
        for (int t = k; t; t = (t - 1) & k) {
          if (popcount(unsigned(t)) < 2) continue;
          int b = k ^ t;
          for (int p = t; p; p &= p - 1)
            for (int q = p & (p - 1); q; q &= q - 1) {
              int z = (p & -p) | (q & -q);
              pre = min(pre, In[i][0][b | z] + out[i][0] + indo[b] +
                                 indi[t ^ z] + out[0][t]);
            }
        }
        prefix[i][k] = pre;
        for (int j = 0; j <= N; j++)
          if (!i || i != j) {
            int cost = In[i][j][k] + out[i][0] + indo[k];

            for (int p = k; p; p = (p - 1) & k)
              if (prefix[i][p] + C[0][j][p ^ k] < cost) {
                cost = prefix[i][p] + C[0][j][p ^ k];
              }
            C[i][j][k] = cost;
          }
      }
  }
  int best(int i, int mask, bool output) {
    auto& cost = output ? C : In;
    int& opt = val[mask][i];
    if (opt) return opt;
    int ends = mask >> K, rem = mask & ((1 << K) - 1);
    if (!ends) return cost[i][0][rem];
    opt = 1000;
    for (int p = ends; p; p &= p - 1) {
      int j = countr_zero(unsigned(p)) + 1;
      for (int a = rem; a >= 0; a = a ? ((a - 1) & rem) : -1)
        opt = min(opt, cost[i][j][a] +
                           best(j, mask ^ (1 << (K + j - 1)) ^ a, output));
    }
    return opt;
  }
};
int main() {
  int i, p, d;
  cin >> d;
  while (cin >> i >> p) {
    auto q = new BestPrice{};
    q->build(d);
    int m = (1 << 15) - 1;
    int a = q->best(0, m, false);
    for (auto& row : q->val) fill(row, row + 11, 0);
    int b = q->best(0, m, true);
    cout << i << " " << a << " " << a + p << " " << b + 7 << endl;
    delete q;
  }
}
