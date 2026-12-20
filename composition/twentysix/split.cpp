#include <cassert>
#include <fstream>
#include <iostream>
#include <string>
using namespace std;
int main(int argc, char **argv) {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  ofstream out[16];
  for (int i = 0; i < 16; i++)
    out[i].open(string(argv[1]) + to_string(i), ios::binary);
  int i;
  unsigned short r[16];
  while (cin >> i) {
    int n = 0;
    do {
      cin >> r[n++];
    } while (cin.peek() != '\n');
    int k = i < 12 && (i % 6 != 3 && i % 6 != 5) ? 11 : 12;
    if (n == k + 3)
      out[i].write((char *)r, 2 * n);
    else
      assert(n == k + 2);
  }
}
