// Necessary test for recovery at cost 34 after notification.
// If date 34 can fail, the nominal first 33 moves must already span.
// Peel these 33 moves in every admissible order, testing the price
// of losing each successive last crossing in that prefix.
#define EXTEND_ONLY
#include "_crossing.cpp"
#include <unordered_map>
using namespace std;
constexpr int L = 33;
static U after[L];
static string root, chosen;
static unordered_map<U, W> seen;
static long long reached[L + 1], solutions, calls;
static int stop;
static bool overflow = false;
static U canDrop;

static void inspect(U left, W cuts) {
  W &old = seen[left];
  cuts &= ~old;
  if (!cuts)
    return;
  old |= cuts;
  int k = __builtin_popcountll(left);
  ++reached[k];
  if (k == stop - 1) {
    ++solutions;
    printf("try %u", cuts);
    for (U r = left; r; r &= r - 1)
      printf(" %d", int(root[__builtin_ctzll(r)]));
    for (auto it = chosen.rbegin(); it != chosen.rend(); ++it)
      printf(" %d", int(*it));
    puts("");
    return;
  }
  for (U select = left; select; select &= select - 1) {
    int i = 63 - __builtin_clzll(select & -select);
    if (after[i] & left)
      continue;
    U j = U(1) << i, less = left ^ j;
    string stem;
    for (U r = less; r; r &= r - 1)
      stem += root[__builtin_ctzll(r)];
    stem += root[i];
    prepare(stem, k, k - 1, false);
    if (current.x.length - (current.x.down(root[i]) ? 1 : -1) > cap)
      continue;
    assert(current.x.length <= cap);
    W possible = cuts;
    if (!(j & canDrop)) {
      wins.clear();
      looking = cuts;
      ++calls;
      visitMore(34 - k, cuts, 0);
      if (steps > allowance) {
        overflow = true;
        return;
      }
      possible &= ~looking;
    }
    if (!possible)
      continue;
    chosen += root[i];
    inspect(less, possible);
    chosen.pop_back();
    if (overflow)
      return;
  }
}

int main(int argc, char **argv) {
  cap = 13;
  stop = argc > 1 ? atoi(argv[1]) : 23;
  assert(1 <= stop && stop <= L);
  allowance = argc > 2 ? atoll(argv[2]) : 1000000000;
  loadBoard();
  int x, t, h, num = 0;
  char tag[16];
  while (scanf("%15s", tag) == 1 && string(tag) == "found") {
    root.clear();
    assert(scanf("%d%d", &t, &h) == 2 && t == L);
    W cuts = 65535;
    for (int i = 0; i < L; ++i) {
      assert(scanf("%d", &x) == 1);
      root += char(x);
      cuts &= ~(1u << x);
    }
    if (!cuts)
      continue;
    ++num;
    W a[30] = {};
    U b[30] = {};
    Front f;
    f.start();
    canDrop = 0;
    for (int i = 0; i < L; ++i) {
      int s = root[i];
      f.swap(s, (s + 1) % 16, s % 8);
      W v = modrow[f.slot[s % 8]];
      U z = U(1) << i;
      while (v) {
        int p = __builtin_ctz(v);
        if (!a[p]) {
          a[p] = v;
          b[p] = z;
          z = 0;
          break;
        }
        v ^= a[p];
        z ^= b[p];
      }
      canDrop |= z;
      after[i] = 0;
      for (int j = i + 1; j < L; ++j)
        if (adjacent[s] & (1u << root[j]))
          after[i] |= U(1) << j;
    }
    seen.clear();
    inspect((U(1) << L) - 1, cuts);
    if (overflow)
      break;
  }
  printf("levels");
  for (int j = 33; j >= stop - 1; --j)
    printf(" %lld", reached[j]);
  printf("\nsummary %d %lld %lld %lld %s\n", num, calls, steps, solutions,
         overflow ? "limit" : "complete");
}
