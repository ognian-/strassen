// Remove one of the original measurements and add two different unused ones.
// Input is d times each requested row in the old basis, and its residue for
// the cyclic quotient. All decisions use integers.
#include <algorithm>
#include <array>
#include <cassert>
#include <gmpxx.h>
#include <iostream>
#include <vector>
using namespace std;
using Z = mpz_class;
using Row = vector<Z>;

static Z exact(const Z &a, const Z &b) {
  Z t;
  assert(mpz_divisible_p(a.get_mpz_t(), b.get_mpz_t()));
  mpz_divexact(t.get_mpz_t(), a.get_mpz_t(), b.get_mpz_t());
  return t;
}

struct Frame {
  int j, w, u;
  Z lo, hi;
};
struct Goal {
  Z best = 0;
  bool active = false;
  vector<Frame> list;
  long long trials = 0, reached = 0;
  bool expensive(const Z &numer, const Z &den, const Z &guard) const {
    return active && numer > (best + guard) * den;
  }
  void submit(int j, int w, int u, const Z &x, const Z &G, const Z &D,
              const Z &guard) {
    ++reached;
    Z v = x * G;
    Z lo = v / D - guard, hi = (v + D - 1) / D + guard;
    if (active && lo > best)
      return;
    if (!active || hi < best) {
      best = hi;
      active = true;
    }
    list.push_back({j, w, u, lo, hi});
  }
  void report() const {
    cout << trials << " " << reached << " " << best << "\n";
    for (auto &t : list)
      if (t.lo <= best)
        cout << t.j << " " << t.w << " " << t.u << " " << t.lo << " "
             << t.hi << "\n";
    cout << "end\n";
  }
};

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, k;
  Z d;
  if (!(cin >> n >> k >> d) || d <= 0 || !n || k < 2)
    return 2;
  int N = n + k;
  Row t(N + 1);
  vector<Row> Y(N, Row(n));
  Z bound = d;
  for (int i = 0; i < N; ++i) {
    if (!(cin >> t[i]))
      return 3;
    for (Z &v : Y[i]) {
      if (!(cin >> v))
        return 3;
      if (abs(v) > bound)
        bound = abs(v);
    }
  }
  // Choose one likely large entry cheaply. Any choice gives a valid
  // lower bound, even if all the approximate coordinates were zero.
  vector<vector<double>> est(k, vector<double>(n));
  Row largest(k);
  vector<bool> single(k);
  for (int i = 0; i < k; ++i) {
    single[i] = gcd(t[i+n],d) == 1;
    for (int l = 0; l < n; ++l) {
      Z v = Y[i+n][l];
      if (abs(v) > largest[i])
        largest[i] = abs(v);
      Z q = (v << 18) / d;
      est[i][l] = q.get_d();
    }
  }

  array<Goal,2> goal;
  long long lower = 0, ok = 0, ruled = 0, both = 0, partial = 0;
  Row a(N+1);
  for (int j = 0; j < n; ++j) {
    for (int i = 0; i < N; ++i)
      a[i] = Y[i][j];
    a[N] = d;
    for (int s = 0; s < k; ++s)
      for (int r = s + 1; r < k; ++r) {
        int w = s, u = r;
        if (abs(a[n+w]) < abs(a[n+u]))
          swap(w,u);
        Z D = abs(a[n+w]);
        if (!D) {
          ++lower;
          continue;
        }
        // In the two-generator presentation of the punctured lattice
        // take both minors with the row w. The surviving coefficient
        // on u must solve the resulting pair of congruences modulo D.
        auto minor = [&](int v) {
          return exact(t[v] * a[n+w] - t[n+w] * a[v], d);
        };
        Z g, P, Q;
        mpz_gcdext(g.get_mpz_t(), P.get_mpz_t(), nullptr, a[n+u].get_mpz_t(),
                   D.get_mpz_t());
        if (g != 1) {
          Z b = minor(n+u), e, h;
          mpz_gcdext(h.get_mpz_t(), e.get_mpz_t(), Q.get_mpz_t(),
                     g.get_mpz_t(), b.get_mpz_t());
          if (h != 1) {
            ++ruled;
            continue;
          }
          ++partial;
          P *= e;
        }
        ++ok;
        both += !single[w] && !single[u];
        int top = 0;
        double high = 0;
        for (int l = 0; l < n; ++l) {
          double v = abs(est[w][j]*est[u][l] - est[u][j]*est[w][l]);
          if (v > high) {
            high = v;
            top = l;
          }
        }
        auto entry = [&](int l) {
          return exact(abs(a[n+w]*Y[n+u][l]-a[n+u]*Y[n+w][l]),d);
        };
        Z G = max(D,entry(top));
        Z denom = D*d;
        Z guard = ((D + d + largest[w])*bound + denom-1)/denom;
        bool full = false;
        for (int z=0;z<2;++z) {
          Goal &target=goal[z];
          Z X = 0;
          bool keep = true;
          for (int i=z==0?0:n;i<(z==0?n:N+1);++i) {
            if(i==n+w || i==n+u)
              continue;
            ++target.trials;
            Z rem = P*a[i];
            if (Q)
              rem += Q*minor(i);
            mpz_mod(rem.get_mpz_t(),rem.get_mpz_t(),D.get_mpz_t());
            if (2*rem>D)
              rem = D-rem;
            if (rem>X) {
              X = rem;
              if (target.expensive(X*G,D,guard)) {
                keep=false;
                break;
              }
            }
          }
          if (!keep)
            continue;
          if (!full) {
            for (int l=0;l<n;++l)
              G=max(G,entry(l));
            full=true;
          }
          target.submit(j,w,u,X,G,D,guard);
        }
      }
  }
  cout << lower << " " << ruled << " " << ok << " " << both << " "
       << partial << "\n";
  for (auto &x:goal)
    x.report();
}
