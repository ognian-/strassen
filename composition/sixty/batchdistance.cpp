// Append to the LVII matching generators through orbits(). Field is F3.
// A ternary vector is a pair of 16-bit masks for its + and - positions.
using namespace std;
struct Vec {
  unsigned p, n;
  unsigned support() const { return p | n; }
  int wt() const { return __builtin_popcount(support()); }
  Vec operator+(Vec y) const {
    auto a = ~support(), b = ~y.support();
    return {(p & b) | (y.p & a) | (n & y.n), (n & b) | (y.n & a) | (p & y.p)};
  }
  Vec walsh() const {
    Vec v = {};
    for (int i = 0; i < 16; i++) {
      int t = 0;
      for (unsigned b = p; b; b &= b - 1)
        t += 1 - 2 * bit(__builtin_ctz(b), i);
      for (unsigned b = n; b; b &= b - 1)
        t -= 1 - 2 * bit(__builtin_ctz(b), i);
      int k = (t + 18) % 3;
      if (k == 1)
        v.p |= 1u << i;
      if (k == 2)
        v.n |= 1u << i;
    }
    return v;
  }
};
Vec pairslot(int i, int j, int mask) {
  unsigned a = 1u << i, b = 1u << j,
           m = (mask & 1 ? a : 0) | (mask & 2 ? b : 0);
  return {(a | b) ^ m, m};
}
int ipow(int n) {
  int ret = 1;
  while (n--)
    ret *= 3;
  return ret;
}
Vec code[8][2187], basis[7];
int norm[8][729], counts[8];
int stage[8][3];
bool strict;

void emit(int i, int j, int result) {
  cout << "row " << result << " " << i << " " << j;
  for (Vec t : basis)
    cout << " " << t.p << " " << t.n;
  cout << "\n";
}
bool test(int k, Vec w, Vec g) {
  basis[k] = w;
  int n = ipow(k), r = counts[k];
  stage[k][0]++;
  copy(code[k], code[k] + n, code[k + 1]);
  copy(norm[k], norm[k] + r, norm[k + 1]);
  int *out = norm[k + 1];
  // Ternary index has coefficient of the new response in its top digit.
  int a = r;
  for (int i = 0; i < n; i++) {
    Vec x = code[k][i];
    code[k + 1][n + i] = x + g;
    code[k + 1][2 * n + i] = x + Vec{g.n, g.p};
    int s = 0;
    for (int u = i; u; u /= 3)
      s += u % 3;
    if (s % 3 == 1)
      continue;
    int idx = i + (s % 3 == 0 ? n : 2 * n);
    if (code[k + 1][idx].wt() < 7)
      return false;
    out[a++] = idx;
  }
  assert(a == n);
  counts[k + 1] = a;
  stage[k][1]++;
  // In the unmarked case we retain all complete single-distance survivors.
  // Otherwise compare just the new responses with all preceding ones.
  if (strict || k == 6) {
    for (int i = strict ? r : 0; i < a; i++) {
      Vec u = code[k + 1][out[i]];
      for (int j = 0; j < i; j++) {
        Vec v = code[k + 1][out[j]];
        int h = __builtin_popcount(u.support() | v.support());
        h += __builtin_popcount((u.p & v.p) | (u.n & v.n));
        if (h < 14) {
          if (!strict && k == 6)
            emit(out[i], out[j], h);
          return false;
        }
      }
    }
  }
  stage[k][2]++;
  if (k == 6)
    emit(0, 0, 14);
  return true;
}
struct Candidate {
  Vec v, H;
  Candidate(Vec x) : v(x), H(x.walsh()) {}
};

void expand(int k, const vector<Candidate> &L, int index, unsigned avail) {
  if (k == 7)
    return;
  for (int j = index; j < int(L.size()); j++) {
    auto t = L[j];
    unsigned b = t.v.support();
    if ((avail & b) != b || __builtin_popcount(avail ^ b) < 2 * (6 - k))
      continue;
    if (test(k, t.v, t.H))
      expand(k + 1, L, j + 1, avail ^ b);
  }
}
void report(int starts) {
  cout << "counts " << starts;
  for (auto &t : stage)
    for (int &v : t) {
      cout << " " << v;
      v = 0;
    }
  cout << "\n";
}

void light(int marks) {
  int k = marks ? 3 : 5;
  int starts = 0;
  strict = marks != 0;
  auto reps = orbits(k);
  Cost mass = 0;
  for (const auto &[g, rep] : reps) {
    mass += rep;
    unsigned rest = 65535;
    for (int i = 0; i < k; i++)
      rest ^= (1u << high(g[i])) | (1u << low(g[i]));
    for (unsigned slots = marks ? rest : 1; slots; slots &= slots - 1) {
      int z = __builtin_ctz(slots);
      // Character modulation on all pairs, preserving the mark if present.
      int shift[16] = {};
      for (int h = 0; h < 16; h++)
        for (int i = 0; i < k; i++) {
          shift[h] |= bit(high(g[i]) ^ (marks ? z : 0), h) << (2 * i);
          shift[h] |= bit(low(g[i]) ^ (marks ? z : 0), h) << (2 * i + 1);
        }
      unsigned avail = rest ^ (marks ? (1u << z) : 0);
      vector<Candidate> L;
      for (auto c = avail; c; c = (c - 1) & avail) {
        int w = __builtin_popcount(c);
        if (w < 2 || w > 4 + marks)
          continue;
        for (auto t = c;; t = (t - 1) & c) {
          L.emplace_back(Vec{t, c ^ t});
          if (!t)
            break;
        }
      }
      int bound = 1 << (2 * k);
      for (int m = 0; m < bound; m++) {
        bool keep = true;
        for (int h = 0; h < 16; h++) {
          int t = m ^ shift[h];
          if (t < m || (!marks && (bound - 1 - t) < m))
            keep = false;
        }
        if (!keep)
          continue;
        starts++;
        if (marks) {
          Vec b = {1u << z, 0};
          if (!test(0, b, b.walsh()))
            continue;
        }
        int i = 0;
        for (; i < k; i++) {
          Vec v = pairslot(high(g[i]), low(g[i]), m >> (2 * i));
          if (!test(i + marks, v, v.walsh()))
            break;
        }
        if (i == k)
          expand(k + marks, L, 0, avail);
      }
    }
  }
  cout << "orbits " << k << " " << reps.size() << " " << mass << "\n";
  report(starts);
}

// Two marks at 0 and 1, opposite marks at 0 and 2. A positive
// pair has either equal or distinct nonzero projections modulo 1.
void heavy() {
  strict = true;
  int starts = 0;
  for (int j : {5, 8}) {
    Vec a = {1, 0}, b = {2, 0}, p = pairslot(4, j, 3);
    ++starts;
    if (!test(0, a, a.walsh()) || !test(1, b, b.walsh()) ||
        !test(2, p, p.walsh()))
      continue;
    vector<Candidate> L;
    unsigned rest = 65535 ^ a.support() ^ b.support() ^ p.support();
    for (auto r = rest; r; r &= r - 1) {
      int x = __builtin_ctz(r);
      if (x & 2)
        continue;
      for (int y = 2; y < 16; y++)
        if (y & 2)
          for (int z = 2; z < 16; z++)
            if ((z & 2) && y != z)
              L.emplace_back(Vec{(1u << x) | (1u << y), 1u << z});
    }
    expand(3, L, 0, rest);
  }
  report(starts);
}
int main() {
  setup();
  light(0);
  light(1);
  heavy();
}
