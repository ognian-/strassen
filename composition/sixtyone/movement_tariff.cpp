// One common unknown price. Reuse the plain and one-mark depth tests
// from LX including the all-positive and impossible-record-count cuts.
#define main movement_old_driver
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#include "../sixty/movement_cohort.cpp"
#pragma GCC diagnostic pop
#undef main

// p = code>>4. For the finite tariff (code&15)-3 is the remaining
// allowance for this label. Owed records any earlier overrun.
// Lower test forgets ALL other caps after the first overrun.
map<Board, int> prompt;
bool exact;
bool finite(Board H, int k, int b, int lag, int owed = 0) {
  if (b < owed * gap)
    return false;
  if (!k)
    return true;
  int n = int(H.size());
  if (n < k)
    return false;
  K h = 0;
  for (int x : H)
    h = insertv(h, x >> 4);
  if (!plain(h, k, b - owed * gap))
    return false;
  Board id = H;
  id.push_back(1024 * k + 32 * b + max(0, lag));
  id.push_back(owed);
  auto [it, ok] = prompt.try_emplace(id, -1);
  if (!ok)
    return it->second >= 0;
  for (int i = 0; i < n; ++i) {
    if (i && H[i] == H[i - 1])
      continue;
    int q = (H[i] & 15) - 3;
    if (!can(drop(h, i), H[i] >> 4, k, b, q, false))
      return false;
  }
  if (lag <= 0 || n == k) {
    it->second = 0;
    return true;
  }
  for (int i = n - 1; i >= 0; --i) {
    if (i + 1 < n && H[i] == H[i + 1])
      continue;
    int p = H[i] >> 4, q = (H[i] & 15) - 3;
    Board R = H;
    R.erase(R.begin() + i);
    for (int d = bits(p); d >= 0; --d) {
      bool pos;
      if (q < 1 + d && !exact)
        pos = plain(drop(h, i), k - 1, b - 1 - d - gap);
      else
        pos = (!stopAtFive || q >= d) &&
              finite(R, k - 1, b - 1 - d, lag - 1 - d, max(owed, 1 + d - q));
      if (!pos)
        continue;
      int m = min(p, 1 << d);
      bool neg;
      if (q <= 0 && !exact)
        neg = plain(insertv(drop(h, i), p - m), k, b - 1 - gap);
      else {
        if (m < p) {
          R.push_back(16 * (p - m) + q + 2);
          sort(R.begin(), R.end());
        }
        neg = finite(R, k, b - 1, lag - 1, max(owed, 1 - q));
      }
      if (neg) {
        it->second = 16 * i + m;
        return true;
      }
      break;
    }
  }
  if (idle && finite(H, k, b - 1, lag - 1, owed)) {
    it->second = 999;
    return true;
  }
  return false;
}

// Unlimited tariff. (code&7) is the cap, bit 3 indicates the
// singleton. At step 24 require two complete policies simultaneously
// from the same surviving board. No later disclosure is available.
bool solo(Board H, int k, int b) {
  if (b < 0)
    return false;
  if (!k)
    return true;
  int n = int(H.size());
  if (n < k)
    return false;
  K h = 0;
  for (int x : H) {
    if (bits(x >> 4) > (x & 7))
      return false;
    h = insertv(h, x >> 4);
  }
  if (!plain(h, k, b))
    return false;
  if (n == k)
    return true;
  Board id = H;
  id.push_back(1024 * k + b);
  auto [it, ok] = prompt.try_emplace(id, -1);
  if (!ok)
    return it->second >= 0;
  for (int i = 0; i < n; ++i) {
    if (i && H[i] == H[i - 1])
      continue;
    int q = H[i] & 7;
    if (!can(drop(h, i), H[i] >> 4, k, b, q, true))
      return false;
  }
  if (b <= 5) {
    Board t[2];
    for (int x : H)
      for (int z = 0; z < 2; z++)
        t[z].push_back(8 * (x >> 4) + (((x >> 3) & 1) == z ? (x & 7) : 7));
    for (auto &v : t) {
      sort(v.begin(), v.end());
      if (!blind(v, k, b, b))
        return false;
    }
    it->second = 0;
    return true;
  }
  for (int i = n - 1; i >= 0; --i) {
    if (i + 1 < n && H[i] == H[i + 1])
      continue;
    int p = H[i] >> 4, q = H[i] & 7;
    Board R = H;
    R.erase(R.begin() + i);
    for (int d = min(bits(p), q - 1); d >= 0; --d) {
      if (!solo(R, k - 1, b - 1 - d))
        continue;
      int m = min(p, 1 << d);
      if (m < p) {
        R.push_back(16 * (p - m) + (H[i] & 15) - 1);
        sort(R.begin(), R.end());
      }
      if (solo(R, k, b - 1)) {
        it->second = 16 * i + m;
        return true;
      }
      break;
    }
  }
  if (idle && solo(H, k, b - 1)) {
    it->second = 999;
    return true;
  }
  return false;
}

Board sizes = {4, 5, 7, 8, 9, 9, 9, 10, 10, 11, 15};
Board start(int z) {
  Board H;
  bool seen = false;
  for (int x : sizes) {
    bool a = x == z && !seen;
    seen |= a;
    H.push_back(16 * x + (!z ? 3 : 8 * a) + (x == 4 ? 3 : x <= 10 ? 4 : 5));
  }
  sort(H.begin(), H.end());
  return H;
}
void singleton(bool relax) {
  prompt.clear();
  decisions.clear();
  idle = relax;
  for (int z : {4, 5, 7, 8, 9, 10, 11, 15}) {
    Board H = start(z);
    for (int i = 0; i < int(H.size()); ++i) {
      int p = H[i] >> 4, q = H[i] & 15;
      if (p != 9 && p != 10)
        continue;
      if (i && H[i] == H[i - 1])
        continue;
      Board R = H;
      R.erase(R.begin() + i);
      bool pos = solo(R, 5, 25);
      R.push_back((p - 8) * 16 + q - 1);
      sort(R.begin(), R.end());
      bool neg = solo(R, 6, 28);
      printf("one %d %d %d %d %d %d %zu\n", relax, z, p, q >> 3, pos, neg,
             prompt.size());
    }
  }
}
void showBoard(bool prices) {
  for (auto &[key, w] : prompt) {
    if (w <= 0)
      continue;
    Board H = key;
    int owed = 0;
    if (prices) {
      owed = H.back();
      H.pop_back();
    }
    int y = H.back();
    H.pop_back();
    printf("%s %d %d %d %d %d", prices ? "finite" : "solo", y >> 10,
           (y % 1024) / (prices ? 32 : 1), owed, w >> 4, w & 15);
    for (int x : H)
      printf(" %d", x);
    puts("");
  }
}
int main() {
  gap = 2;
  exact = stopAtFive = true;
  idle = false;
  bool ok = finite(start(0), 6, 29, 29);
  printf("test 29 2 %d %zu\n", ok, prompt.size());
  showBoard(true);
  prompt.clear();
  gap = 3;
  exact = stopAtFive = false;
  idle = true;
  ok = finite(start(0), 6, 29, 25);
  printf("test 25 3 %d %zu\n", ok, prompt.size());
  singleton(false);
  showBoard(false);
  singleton(true);
  printf("visited %d\n", filled);
}
