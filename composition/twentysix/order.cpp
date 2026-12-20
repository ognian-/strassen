// Forward last-use search. Any ready step releasing an input is safe.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <unordered_set>
using namespace std;
using Mask = unsigned long long;
Mask users[84], deps[64];
int input[64][2], cap;
unordered_set<Mask> seen;
int sequence[64];
bool limit;
bool solve(Mask pending, int live) {
  if (!pending)
    return true;
  if (seen.size() >= 250000) {
    limit = true;
    return false;
  }
  if (!seen.insert(pending).second)
    return false;
  Mask avail = 0;
  for (Mask q = pending; q; q &= q - 1) {
    int i = __builtin_ctzll(q);
    if (deps[i] & pending)
      continue;
    Mask bit = 1ULL << i;
    int count = 0;
    for (int a : input[i])
      if ((users[a] & (pending | (1ULL << 63))) == bit)
        count++;
    if (count) {
      sequence[__builtin_popcountll(pending) - 1] = i + 19;
      return solve(pending ^ bit, live + 1 - count);
    }
    avail |= bit;
  }
  if (live >= cap)
    return false;
  for (Mask q = avail; q; q &= q - 1) {
    int i = __builtin_ctzll(q);
    sequence[__builtin_popcountll(pending) - 1] = i + 19;
    if (solve(pending ^ (1ULL << i), live + 1))
      return true;
    if (limit)
      return false;
  }
  return false;
}
int main() {
  int n, lo, hi, nt;
  while (cin >> n >> lo >> hi >> nt) {
    assert(n < 63);
    fill(users, users + 84, 0);
    for (int i = 0, x; i < nt; i++) {
      cin >> x;
      users[x] = 1ULL << 63;
    }
    for (int i = 0; i < n; i++) {
      deps[i] = 0;
      for (int &a : input[i]) {
        cin >> a;
        users[a] |= 1ULL << i;
        if (a >= 19)
          deps[i] |= 1ULL << (a - 19);
      }
      assert(input[i][0] != input[i][1]);
    }
    int start = 0;
    for (int i = 0; i < 19; i++)
      start += users[i] != 0;
    for (cap = lo; cap < hi; cap++) {
      limit = false;
      seen.clear();
      bool ok = solve(((1ULL << n) - 1), start);
      cout << cap << " " << seen.size() << " " << (limit ? -1 : int(ok)) << " ";
      if (ok) {
        for (int i = n - 1; i >= 0; i--)
          cout << sequence[i] << " ";
        break;
      }
    }
    cout << "-1\n";
  }
}
