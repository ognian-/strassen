// Sign five binary words toward a single received message.
// A column and its complement give the same two choices of sign.
#include <algorithm>
#include <array>
#include <iostream>

using namespace std;

using Vec = array<int, 5>;
array<int, 65536> score;

void visit(int next, int mask, Vec sums) {
  // Assess a subset when the largest type in it has just been added.
  score[mask] = max(score[mask], *min_element(sums.begin(), sums.end()));
  if (next == 16) return;
  for (int i = next; i < 16; ++i) {
    Vec positive = sums, negative = sums;
    for (int j = 0; j < 5; j++) {
      int v = 1 - 2 * (i >> j & 1);
      positive[j] += v;
      negative[j] -= v;
    }
    visit(i + 1, mask | (1 << i), positive);
    visit(i + 1, mask | (1 << i), negative);
  }
}
int main() {
  score.fill(-17);
  visit(0, 0, {});
  for (int x : score) cout << x << " ";
  cout << "\n";
}
