// Minimum Hamming distance from the parity tensor to three boxes.
#include <bit>
#include <iostream>
#include <vector>
using namespace std;
using U = unsigned long long;
int main() {
  vector<U> m;
  U target = 0;
  for (int i = 0; i < 2; ++i)
    for (int j = 0; j < 2; ++j)
      for (int k = 0; k < 2; ++k)
        target |= 1ULL << ((2 * i + j) * 16 + (2 * j + k) * 4 + 2 * i + k);
  for (int a = 1; a < 16; a++)
    for (int b = 1; b < 16; b++)
      for (int c = 1; c < 16; c++) {
        U mask = 0;
        for (int t = 0; t < 64; t++)
          if ((a >> (t / 16) & 1) && (b >> (t / 4 % 4) & 1) &&
              (c >> (t % 4) & 1))
            mask |= 1ULL << t;
        m.push_back(mask);
      }
  int n = m.size(), best = 64;
  U count = 0, exact = 0;
  for (int i = 0; i < n; i++)
    for (int j = i; j < n; j++) {
      U x = target ^ m[i] ^ m[j];
      for (int k = j; k < n; k++) {
        int z = popcount(x ^ m[k]);
        if (z > best)
          continue;
        if (z < best) {
          best = z;
          count = exact = 0;
        }
        count++;
        if (!((m[i] & m[j]) | (m[j] & m[k]) | (m[i] & m[k])))
          exact++;
      }
    }
  cout << best << " " << count << " " << exact << endl;
}
