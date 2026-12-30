// Distinct distances on disjoint gap paths, growing from both ends.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <vector>
using namespace std;

using Bits = uint64_t;
using Count = unsigned long long;
constexpr int N = 44;
static int n, m, limit, op[N], rem[N], deg[N], adj[N][2], D[N];
static bool used[N * N];
static Count nodes, solutions, budget, failed[N], cross[N], attained[N];
static Count debts[N];
static int money, ends, triples;
static Bits available3;
// Optional, explicitly non-exhaustive subtree size measurement.
using Wide = __uint128_t;
static Wide volume, weight;
static uint64_t seed;
static bool stop, first;
static int stack[N * N], lean;
static Bits bit(int j) { return Bits(1) << j; }
static int low(Bits a) { return __builtin_ctzll(a); }

static void record() {
  ++solutions;
  int seen = 0;
  for (int i = 1; i <= n; ++i)
    if (D[i] == 1 && op[i] > i)
      ++seen;
  assert(seen * 2 == int(count(D + 1, D + n + 1, 1)));
  if (solutions > 2)
    return;
  printf("w");
  for (int i = 1; i <= n; ++i)
    if (D[i] == 1 && op[i] > i) {
      printf(" 0");
      int x = i, a = 0;
      while (x) {
        printf(" %d", x);
        int b = adj[x][0] == a ? (deg[x] == 2 ? adj[x][1] : 0) : adj[x][0];
        a = x;
        x = b;
      }
    }
  printf("\n");
  fflush(stdout);
}

static int distances(int a, int *prefix) {
  int u = a, prev = 0, t = 0, s = 0;
  while (u) {
    s += u;
    prefix[t++] = s;
    int nxt = 0;
    if (deg[u])
      nxt = adj[u][0] != prev ? adj[u][0] : deg[u] == 2 ? adj[u][1] : 0;
    prev = u;
    u = nxt;
  }
  return t;
}

static bool buy(int a, int b) {
  int X[N], Y[N], h = distances(a, X), g = distances(b, Y);
  for (int i = 0; i < h; i++)
    for (int j = !i; j < g; j++) {
      int v = X[i] + Y[j];
      if (used[v])
        return false;
      used[v] = true;
      stack[lean++] = v;
    }
  return true;
}

static bool feasible(int a, int b) {
  int t = lean;
  bool ok = buy(a, b);
  while (lean > t)
    used[stack[--lean]] = false;
  return ok;
}

// An isolated interior gap needs a *pair* of compatible openings.
static Bits partnered(int i, Bits p) {
  Bits answer = 0;
  for (Bits o = p; o; o &= o - 1) {
    int a = low(o);
    for (Bits x = (o & (o - 1)) & ~bit(op[a]); x; x &= x - 1) {
      int b = low(x);
      int k = a + b + i;
      if (used[k] || (deg[a] && used[k + adj[a][0]]) ||
          (deg[b] && used[k + adj[b][0]]))
        continue;
      answer |= bit(a) | bit(b);
    }
  }
  return answer;
}

static int lower(Bits p, int k) {
  int total = 0;
  for (; k; --k) {
    if (!p)
      return 100000;
    total += n + 1 + low(p);
    p &= p - 1;
  }
  return total;
}

static void dfs(Bits avail, Bits sums, int step) {
  if (++nodes > budget && !(limit & 16)) {
    stop = true;
    return;
  }
  if (limit & 16)
    volume += weight;
  ++attained[step];
#ifdef LVII_TEST_DEPTH
  if (step == LVII_TEST_DEPTH)
    return;
#endif
  if (limit & 8) {
    if (lower(sums, ends) + lower(available3, triples) > money) {
      ++debts[step];
      return;
    }
  }
  if (!sums) {
    assert(!avail);
    if (limit & 8)
      assert(!money && !ends && !triples);
    record();
    if (first)
      stop = true;
    return;
  }
  Bits colors[N] = {}, choices = 0, cand[N] = {};
  int x = 0, mode = 0, best = 100;
  for (Bits o = avail; o; o &= o - 1) {
    int i = low(o), used1 = deg[i] ? adj[i][0] : 0;
    Bits p = (sums << (n + 1 - i)) & avail & ~(bit(i) | bit(op[i]));
    Bits good = p;
    for (Bits b = p; b; b &= b - 1) {
      int j = low(b), k = i + j;
      if ((used1 && used[k + used1]) || (deg[j] && used[k + adj[j][0]])) {
        good ^= bit(j);
        continue;
      }
      if ((limit & 2) && i < j && deg[i] + deg[j] && !feasible(i, j)) {
        good ^= bit(j);
        continue;
      }
    }
    for (Bits z = good & (bit(i) - 1); z; z &= z - 1)
      if (!(cand[low(z)] & bit(i)))
        good ^= z & -z;
    if (rem[i] == 2 && (limit & 4) && __builtin_popcountll(good) <= 9)
      good = partnered(i, good);
    cand[i] = good;
    for (Bits z = good & (bit(i) - 1); z; z &= z - 1)
      colors[i + low(z) - n - 1] |= z & -z;
    int options = __builtin_popcountll(good);
    if (options < rem[i]) {
      ++failed[step];
      return;
    }
    if (rem[i] == 1 && options < best) {
      mode = 1;
      x = i;
      choices = good;
      best = options;
    } else if (rem[i] == 2 && options == 2 && best > 1) {
      mode = 1;
      x = i;
      choices = good & -good;
      best = 1;
    }
  }
  for (Bits o = sums; o; o &= o - 1) {
    int i = low(o), k = __builtin_popcountll(colors[i]);
    if (!k) {
      ++failed[step];
      return;
    }
    if (k < best) {
      best = k;
      x = i + n + 1;
      choices = colors[i];
      mode = 2;
    }
  }
  assert(mode && choices);
  if (limit & 16) {
    seed ^= seed << 13;
    seed ^= seed >> 7;
    seed ^= seed << 17;
    unsigned k = __builtin_popcountll(choices);
    weight *= k;
    for (unsigned j = seed % k; j; --j)
      choices &= choices - 1;
    choices &= -choices;
  }
  for (; choices && !stop; choices &= choices - 1) {
    int b = low(choices), a = mode == 1 ? x : x - b;
    int t = lean;
    if (buy(a, b)) {
      const int cash = money, e = ends, r = triples;
      const Bits older = available3;
      if (limit & 8) {
        for (int s : {a, b}) {
          if (D[s] == 1) {
            money -= a + b;
            --ends;
          } else if (deg[s]) {
            money -= a + b + adj[s][0];
            --triples;
          }
        }
        for (int j = t; j < lean; ++j)
          if (stack[j] < n + 65)
            available3 &= ~bit(stack[j] - n - 1);
      }
      int u = op[a], v = op[b];
      assert(u != b);
      op[u] = v;
      op[v] = u;
      adj[a][deg[a]++] = b;
      adj[b][deg[b]++] = a;
      Bits next = avail;
      if (!--rem[a])
        next ^= bit(a);
      if (!--rem[b])
        next ^= bit(b);
      dfs(next, sums ^ bit(a + b - n - 1), step + 1);
      ++rem[a];
      ++rem[b];
      --deg[a];
      --deg[b];
      op[u] = a;
      op[v] = b;
      money = cash;
      ends = e;
      triples = r;
      available3 = older;
    } else
      ++cross[step];
    while (lean > t)
      used[stack[--lean]] = false;
  }
}

int main() {
  while (scanf("%d%d%llu%d", &n, &m, &budget, &limit) == 4) {
    assert(n > 0 && n < N && m >= 0 && m < n);
    Bits avail = 0, sums = 0;
    stop = false;
    first = limit & 1;
    nodes = solutions = lean = 0;
    fill(used, used + N * N, false);
    for (int i = 1; i <= n; i++) {
      int q = scanf("%d", D + i);
      assert(q == 1);
      used[i] = true;
      op[i] = i;
      rem[i] = D[i];
      deg[i] = 0;
      if (rem[i])
        avail |= bit(i);
    }
    for (int j = 0; j < m; j++) {
      int a;
      int q = scanf("%d", &a);
      assert(q == 1 && a > n && a < 2 * n && !used[a]);
      sums |= bit(a - n - 1);
      used[a] = true;
    }
    fill(failed, failed + N, 0);
    fill(cross, cross + N, 0);
    fill(attained, attained + N, 0);
    if (limit & 8) {
      ends = triples = money = 0;
      int big = 0;
      for (int i = 1; i <= n; ++i) {
        if (D[i] == 1) {
          assert(big + i <= n);
          ++ends;
          big = i;
        }
        if (D[i] == 2) {
          ++triples;
          money -= i;
        }
      }
      for (Bits o = sums; o; o &= o - 1)
        money += 2 * (n + 1 + low(o));
      // Only rely on this lower bound when all triples fit the bit vector.
      assert((n - 1) + (n - 2) <= 64);
      available3 = ~sums;
    }
    fill(debts, debts + N, 0);
    if (limit & 16) {
      seed = 72719;
      volume = 0;
      for (Count j = 0; j < budget; ++j) {
        weight = 1;
        dfs(avail, sums, 0);
      }
      printf("k %llu %.4Le\n", budget, (long double)volume / budget);
    } else
      dfs(avail, sums, 0);
    printf("s %llu %llu %d\n", nodes, solutions, int(stop));
    for (auto row : {failed, cross, attained}) {
      for (int j = 0; j <= m; j++)
        printf("%llu ", row[j]);
      printf("\n");
    }
    if (limit & 8) {
      for (int j = 0; j <= m; j++)
        printf("%llu ", debts[j]);
      printf("\n");
    }
    fflush(stdout);
  }
}
