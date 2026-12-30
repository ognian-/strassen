// Produce independently checkable lean4export v3.1 slices. Uses TWO passes on
// the SAME unmodified export. Input is a prefix-closed expression DAG. Pass 1
// marks all needed expressions. Pass 2 retains names and levels, drops other
// declarations and renumbers only expression IDs. See verification.md.
// c++ -std=c++20 -O2 prune.cpp -lsimdjson -o prune
#include <algorithm>
#include <array>
#include <bit>
#include <charconv>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <limits>
#include <simdjson.h>
#include <stdexcept>
#include <string>
#include <string_view>
#include <sys/mman.h>
#include <unistd.h>
#include <vector>

using U = uint32_t;
using W = uint64_t;
using View = std::string_view;
using Json = simdjson::dom::element;
using std::string;

void check(bool ok, const char *error) {
    if (!ok)
        throw std::runtime_error(error);
}
U number(Json j) {
    auto x = j.get_uint64().value();
    check(x <= std::numeric_limits<U>::max(), "large index");
    return static_cast<U>(x);
}
constexpr U empty = std::numeric_limits<U>::max();

struct Selection {
    std::vector<bool> flags;
    U left = 0;
    explicit Selection(const char *file) {
        std::ifstream in(file);
        string line;
        while (std::getline(in, line)) {
            U n;
            auto [p, ec] = std::from_chars(line.data(), line.data() + line.size(), n);
            check(ec == std::errc{} && n && p < line.data() + line.size() && *p == '\t', "bad ID");
            if (n >= flags.size())
                flags.resize(size_t(n) + 1);
            check(!flags[n], "repeated ID");
            flags[n] = true;
            ++left;
        }
        check(left && in.eof(), "empty or truncated selection");
    }
    template <class Callback> bool record(Json j, Callback fn) {
        U want = 0, skip = 0;
        auto member = [&](Json d) {
            U n = number(d["name"]);
            if (n >= flags.size() || !flags[n]) {
                ++skip;
                return;
            }
            flags[n] = false;
            ++want;
            --left;
            fn(d);
        };
        auto obj = j.get_object().value();
        check(obj.size() == 1, "unexpected record");
        for (auto [k, d] : obj) {
            if (k == "inductive") {
                for (auto part : {"types", "ctors", "recs"}) {
                    auto members = d[part].get_array().value();
                    for (Json u : members)
                        member(u);
                }
            } else
                member(d);
        }
        check(!(skip && want), "partial inductive");
        return want != 0;
    }
};

struct Marks {
    std::vector<W> data;
    std::vector<U> offset;
    U count = 0;
    bool test(U i) const { return i / 64 < data.size() && ((data[i / 64] >> (i % 64)) & 1); }
    bool mark(U i) {
        if (test(i))
            return false;
        if (i / 64 >= data.size())
            data.resize(1 + i / 64);
        data[i / 64] |= W(1) << (i % 64);
        ++count;
        return true;
    }
    U index(U i) const {
        check(test(i), "unmarked expression reference");
        return offset[i / 64] + std::popcount(data[i / 64] & ((W(1) << (i % 64)) - 1));
    }
    void dump(const char *table) const {
        std::ofstream s(table, std::ios::binary);
        s.write(reinterpret_cast<const char *>(data.data()),
                std::streamsize(data.size() * sizeof(W)));
        s.close();
        check(bool(s), "writing marks");
    }
    void load(const char *table) {
        std::ifstream s(table, std::ios::binary | std::ios::ate);
        auto n = s.tellg();
        check(n > 0 && n % sizeof(W) == 0, "bad marks");
        data.resize(size_t(n) / sizeof(W));
        s.seekg(0);
        check(bool(s.read(reinterpret_cast<char *>(data.data()), n)), "reading marks");
        offset.reserve(data.size());
        for (auto b : data) {
            offset.push_back(count);
            count += std::popcount(b);
        }
    }
};

class Mark {
    using Node = std::array<U, 2>;
    static constexpr size_t slots = (size_t(1) << 31) - 1;
    static constexpr size_t bytes = slots * sizeof(Node);
    Node *dag;
    Marks keep;
    U extra = slots;
    std::vector<U> stack;
    void need(U root) {
        check(root < next, "forward root");
        stack.push_back(root);
        while (!stack.empty()) {
            auto i = stack.back();
            stack.pop_back();
            if (i == empty || (i < next && !keep.mark(i)))
                continue;
            stack.push_back(dag[i][0]);
            stack.push_back(dag[i][1]);
        }
    }
    void expr(Json j) {
        check(next + 1 < extra, "DAG overflow");
        Node a = {empty, empty};
        auto o = j.get_object().value();
        for (auto [k, d] : o) {
            if (k == "ie")
                continue;
            auto sub = [&](View name) {
                auto i = number(d[name]);
                check(i < next, "child is not earlier");
                return i;
            };
            if (k == "app")
                a = {sub("arg"), sub("fn")};
            else if (k == "lam" || k == "forallE")
                a = {sub("body"), sub("type")};
            else if (k == "proj")
                a = {sub("struct"), empty};
            else if (k == "letE") {
                dag[--extra] = {sub("type"), sub("value")};
                a = {sub("body"), extra};
            } else
                check(k == "const" || k == "sort" || k == "bvar" || k == "natVal" || k == "strVal",
                      "unknown expression or unsupported metadata");
        }
        dag[next++] = a;
    }

  public:
    U next = 0, records = 0;
    explicit Mark(string scratch) {
        auto file = scratch + "/mark-XXXXXX";
        auto fd = mkstemp(file.data());
        check(fd >= 0 && unlink(file.c_str()) == 0 && ftruncate(fd, bytes) == 0,
              "cannot size scratch");
        void *p = mmap(nullptr, bytes, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
        check(p != MAP_FAILED && close(fd) == 0, "cannot map scratch");
        dag = static_cast<Node *>(p);
    }
    ~Mark() { munmap(dag, bytes); }
    void line(Selection &take, Json j, View) {
        Json index;
        if (!j["ie"].get(index)) {
            check(number(index) == next, "missing expression");
            expr(j);
        } else if (j["in"].get(index) && j["il"].get(index) && j["meta"].get(index)) {
            if (take.record(j, [&](Json d) {
                    need(number(d["type"]));
                    Json e;
                    if (!d["value"].get(e))
                        need(number(e));
                    if (!d["rules"].get(e)) {
                        auto rules = e.get_array().value();
                        for (Json rule : rules)
                            need(number(rule["rhs"]));
                    }
                }))
                ++records;
        }
    }
    void finish(const char *table) {
        keep.dump(table);
        std::cerr << "records=" << records << " expressions=" << keep.count << " through=" << next
                  << '\n';
    }
};

class Write {
    Marks keep;
    U next = 0, records = 0, written = 0;
    // The exported stream uses compact ASCII property names. Scan actual
    // JSON string tokens (so an escaped key in a literal cannot be a hit).
    // Only the following unsigned, unquoted fields refer to expressions.
    // "value" in the supported schema is the value of a let or declaration.
    void renumber(View s) {
        size_t start = 0;
        for (size_t i = 0; i < s.size(); ++i) {
            if (s[i] != '"')
                continue;
            size_t a = ++i;
            while (i < s.size() && s[i] != '"') {
                if (s[i] == '\\')
                    ++i;
                ++i;
            }
            check(i < s.size(), "string");
            auto key = s.substr(a, i - a);
            if (i + 2 >= s.size() || s[i + 1] != ':')
                continue;
            if (!(key == "ie" || key == "body" || key == "type" || key == "fn" || key == "arg" ||
                  key == "value" || key == "rhs" || key == "struct"))
                continue;
            auto p = i + 2;
            U n;
            auto [last, ec] = std::from_chars(s.data() + p, s.data() + s.size(), n);
            check(ec == std::errc{}, "expression ID expected");
            std::cout << s.substr(start, p - start) << keep.index(n);
            start = size_t(last - s.data());
            i = start - 1;
        }
        std::cout << s.substr(start) << '\n';
    }

  public:
    explicit Write(const char *table) { keep.load(table); }
    void line(Selection &take, Json j, View s) {
        Json index;
        if (!j["ie"].get(index)) {
            check(number(index) == next, "missing expression");
            if (keep.test(next)) {
                check(keep.index(next) == written, "order");
                renumber(s);
                ++written;
            }
            ++next;
        } else if (!j["in"].get(index) || !j["il"].get(index) || !j["meta"].get(index)) {
            std::cout << s << '\n';
        } else if (take.record(j, [](Json) {})) {
            renumber(s);
            ++records;
        }
    }
    void finish(const char *) {
        check(keep.count == written, "incomplete expression stream");
        std::cout.flush();
        std::cerr << "records=" << records << " expressions=" << written << " through=" << next
                  << '\n';
    }
};

template <class T> void pass(Selection &pick, T &work, const char *table) {
    simdjson::dom::parser reader;
    string s;
    W lines = 0;
    // Drain the stream so an upstream digest still checks the entire export.
    while (std::getline(std::cin, s)) {
        if (pick.left) {
            Json j = reader.parse(s).value();
            if (!lines)
                check(j["meta"]["format"]["version"].get_string().value() == "3.1.0", "format");
            work.line(pick, j, s);
        }
        if (++lines % 50000000 == 0)
            std::cerr << "lines=" << lines << " remaining=" << pick.left << '\n';
    }
    check(!pick.left && std::cin.eof(), "incomplete input");
    work.finish(table);
}

int main(int argc, char **argv) {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::cout.exceptions(std::ios_base::badbit | std::ios_base::failbit);
    try {
        check(argc == 5, "usage: prune mark|write selection.tsv marks.bin scratch-directory");
        Selection take(argv[2]);
        if (View(argv[1]) == "mark") {
            Mark f(argv[4]);
            pass(take, f, argv[3]);
        } else {
            check(View(argv[1]) == "write", "mode");
            Write f(argv[3]);
            pass(take, f, argv[3]);
        }
    } catch (const std::exception &e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
