// Membership oracle for 32 short positive intervals. Enumerate multiples
// of each prime once per base, independently of the charged search order.
#include <cassert>
#include <cmath>
#include <iostream>
#include <vector>
using namespace std;
int main() {
  vector<long long> data;
  for (long long v; cin >> v;)
    data.push_back(v);
  int limit = 1 + int(sqrt(data.back() + 511));
  vector<unsigned char> composite(limit + 1);
  vector<int> primes;
  for (int k = 2; k <= limit; k++)
    if (!composite[k]) {
      primes.push_back(k);
      if (k <= limit / k)
        for (int j = k * k; j <= limit; j += k)
          composite[j] = 1;
    }
  for (long long b : data) {
    assert(b > limit);
    bool used[512] = {};
    for (int p : primes) {
      if (1LL * p * p > b + 511)
        break;
      int offset = p - b % p;
      for (int j = offset; j <= 511; j += p)
        used[j] = true;
    }
    for (int j = 1; j <= 511; j += 2)
      cout << !used[j];
    cout << '\n';
  }
}
