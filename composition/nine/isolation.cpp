// Frozen policies for decimal isolation. No centre labels enter the
// scores except that every centre is supplied as prime.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Count = long long;
constexpr int limit = 10000000;
enum Policy { Natural, CountOnly, Position, Signed, Power, Double, Diagonal };
const int budgets[] = {700, 1200, 4000, 8000, 16000, 24000};
struct Ledger {
  Count digits = 0, reads = 0, ops = 0, sort = 0, cache = 0, mods = 0,
        marks = 0;
  Count total() const {
    return digits + reads + ops + sort + cache + mods + marks;
  }
};
struct Row {
  int left, secondary, n;
};
using Factors = vector<unsigned short>;
using Clock = chrono::steady_clock;
struct Change {
  int delta, ok;
};
struct Star {
  Change edits[7][9];
  int sizes[7] = {};
  int hits[7] = {};
  int total = 0;
  Star(int n, const Factors &screen, Ledger &bill) {
    int place = 1;
    for (int i = 0; i < 7; i++, place *= 10) {
      int d = n / place % 10;
      for (int a = (i == 6); a < 10; a++)
        if (a != d) {
          int u = (a - d) * place;
          int ok = !screen[n + u];
          edits[i][sizes[i]++] = {u, ok};
          hits[i] += ok;
        }
      total += hits[i];
    }
    bill.digits += 14 + 62;
    bill.reads += 62;
    bill.ops += 62 + 7;
  }
  Row score(int n, int policy, const Factors &screen, Ledger &bill) const {
    int v = 0;
    if (policy == Position) {
      for (int h : hits)
        v += (h == 0);
      bill.ops += 14;
    } else if (policy >= Signed) {
      for (int j = 1; j < 7; j++)
        for (int i = 0; i < j; i++) {
          for (int a = 0; a < sizes[i]; a++)
            for (int b = 0; b < sizes[j]; b++) {
              auto x = edits[i][a], y = edits[j][b];
              int z = !screen[n + x.delta + y.delta];
              if (policy == Double)
                v += z;
              else if (policy == Diagonal)
                v += z & (1 - x.ok) & (1 - y.ok);
              else {
                int mixed = 1 - x.ok - y.ok + z;
                v += policy == Signed ? mixed : mixed * mixed;
              }
            }
          Count pairs = sizes[i] * sizes[j];
          bill.reads += pairs;
          // Two address additions, accumulation, then any local contrast.
          bill.ops += pairs * (3 + (policy == Double   ? 0
                                    : policy == Signed ? 3
                                                       : 4));
        }
    }
    return {total, -v, n};
  }
};
void order(vector<Row> &rows, Ledger &bill) {
  // Stable mergesort, numeric tie break inherited from enumeration.
  vector<Row> tmp(rows.size());
  int n = rows.size();
  for (int k = 1; k < n; k *= 2) {
    for (int a = 0; a < n; a += 2 * k) {
      int b = min(a + k, n), c = min(a + 2 * k, n), x = a, y = b;
      for (int j = a; j < c; j++) {
        bool take = x < b;
        if (take && y < c) {
          bill.sort++;
          take = pair(rows[x].left, rows[x].secondary) <=
                 pair(rows[y].left, rows[y].secondary);
        }
        tmp[j] = take ? rows[x++] : rows[y++];
        bill.sort++;
      }
    }
    tmp.swap(rows);
  }
}
int trial(int n, const vector<int> &primes, Ledger &bill) {
  for (int p : primes) {
    if (p * p > n)
      return 0;
    bill.mods++;
    if (n % p == 0)
      return p;
  }
  return 0;
}
void run(int lo, int q, int mode, const vector<int> &centres,
         const vector<int> &primes, const Factors &truth) {
  Ledger bill;
  auto start = Clock::now();
  Factors screen(limit);
  for (int p : primes) {
    if (p > q)
      break;
    for (int j = p * p; j < limit; j += p) {
      screen[j] = p;
      bill.marks++;
    }
  }
  // Cache entry 1 denotes verified prime, zero means untested.
  Factors cache(limit);
  for (int n : centres) {
    int witness = trial(n, primes, bill);
    assert(!witness);
    cache[n] = 1;
    bill.cache++;
  }
  auto trained = Clock::now();
  vector<Row> rows;
  for (int n : centres)
    rows.push_back(mode == Natural
                       ? Row{0, 0, n}
                       : Star(n, screen, bill).score(n, mode, screen, bill));
  if (mode != Natural)
    order(rows, bill);
  auto scored = Clock::now();
  Count before = bill.total(), tests = 0, reused = 0, visited = 0;
  int completed = 0, isolated = 0;
  vector<int> found;
  array<int, 6> done = {}, hits = {};
  Count last = 0;
  auto verify = [&](int n) {
    tests++;
    auto &v = cache[n];
    bill.cache++;
    if (v)
      reused++;
    else {
      bill.reads++;
      int w = screen[n];
      if (w) {
        bill.mods++;
        assert(n % w == 0 && w < n);
      } else
        w = trial(n, primes, bill);
      v = w ? w : 1;
      bill.cache++;
    }
    // Independent full sieve is used only for validation.
    assert((v == 1) == (!truth[n]));
    return v == 1;
  };
  for (auto row : rows) {
    int n = row.n;
    auto star = Star(n, screen, bill);
    bool rejected = false;
    // Check survivors first. A complete star must still supply a
    // proper divisor for every blocked point.
    for (int pass = 1; pass >= 0 && !rejected; pass--)
      for (int i = 0; i < 7 && !rejected; i++)
        for (int j = 0; j < star.sizes[i]; j++) {
          Change x = star.edits[i][j];
          bill.ops++;
          if (x.ok == pass && verify(n + x.delta)) {
            rejected = true;
            break;
          }
        }
    visited += star.total;
    completed++;
    if (!rejected) {
      isolated++;
      found.push_back(n);
      last = bill.total();
    }
    for (int i = 0; i < 6; i++)
      if (bill.total() <= Count(budgets[i]) * centres.size()) {
        done[i] = completed;
        hits[i] = isolated;
      }
  }
  auto end = Clock::now();
  cout << lo << " " << q << " " << mode << " " << completed << " " << before
       << " " << bill.total() << " " << last << " " << tests << " " << reused
       << " " << visited;
  for (auto x : {bill.digits, bill.reads, bill.ops, bill.sort, bill.cache,
                 bill.mods, bill.marks})
    cout << " " << x;
  for (int i = 0; i < 6; i++)
    cout << " " << budgets[i] << " " << done[i] << " " << hits[i];
  cout << " " << isolated;
  for (int v : found)
    cout << " " << v;
  cout << endl;
  cerr << chrono::duration<double>(trained - start).count() << " "
       << chrono::duration<double>(scored - trained).count() << " "
       << chrono::duration<double>(end - scored).count() << endl;
}
int main() {
  Factors truth(limit);
  vector<int> primes;
  for (int p = 2; p * p < limit; p++)
    if (!truth[p]) {
      primes.push_back(p);
      for (int j = p * p; j < limit; j += p)
        truth[j] = p;
    }
  for (int lo : {1 << 20, 1 << 21}) {
    vector<int> centres;
    for (int i = lo; i < 2 * lo; i++)
      if (!truth[i])
        centres.push_back(i);
    for (int q : {31, 97})
      for (int i = 0; i < 7; i++)
        run(lo, q, i, centres, primes, truth);
  }
}
