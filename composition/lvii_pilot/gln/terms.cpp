// Read Lean 4 export v3.1 NDJSON on stdin. Write direct constant references
// to a TSV. This is a dependency reader, not a proof checker.
// Build with c++ -std=c++20 -O2 terms.cpp -lsimdjson -o terms.
// Supply a scratch DIRECTORY with room for an expression DAG (~14 GB for gln).
#include <simdjson.h>
#include <sys/mman.h>
#include <unistd.h>

#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <exception>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

using U = uint32_t;
using Expr = std::array<U, 2>;
using Json = simdjson::dom::element;
using View = std::string_view;

static void require(bool test, const char *message) {
    if (!test)
        throw std::runtime_error(message);
}

static U number(Json j) {
    auto x = j.get_uint64().value();
    require(x <= std::numeric_limits<U>::max(), "large index");
    return static_cast<U>(x);
}

// Numeric ids are authoritative. Escape punctuation in name components
// when rendering names for display. #n denotes Name.num, not Name.str.
static std::string escaped(View segment) {
    std::string s;
    for (char c : segment) {
        if (c == '.' || c == '\\' || c == '#')
            s += '\\';
        if (c == '\t')
            s += "\\t";
        else if (c == '\n')
            s += "\\n";
        else if (c == '\r')
            s += "\\r";
        else if (!c)
            s += "\\0";
        else
            s += c;
    }
    return s;
}

class Reader {
    // Expression 0 is legal. The high bit distinguishes projected atoms
    // and is reserved alone to mean an empty set of referenced constants.
    static constexpr U leaf = 1u << 31;
    static constexpr U slots = leaf - 1;
    static constexpr size_t length = size_t(slots) * sizeof(Expr);
    U next = 0, top = slots, level = 1;
    uint64_t records = 0, declarations = 0;
    bool metadata = false;
    Expr *nodes;
    std::vector<std::pair<U, std::string>> names{{0, ""}};
    std::vector<bool> declared{false}, seen;
    std::vector<U> stack, touched, refs;
    simdjson::dom::parser parser;
    std::string full(U n) const {
        std::string s;
        while (n) {
            const auto &[pre, atom] = names.at(n);
            s = atom + (s.empty() ? "" : "." + s);
            n = pre;
        }
        return s;
    }
    U atom(U index) const {
        require(index > 0 && index < names.size(), "invalid name");
        return leaf | index;
    }
    U expr(U index) const {
        require(index < next, "expression forward reference");
        // Inline leaves and unary aliases. Never expand a shared binary node.
        return nodes[index][1] == leaf ? nodes[index][0] : index;
    }
    static Expr join(U x, U y = leaf) {
        return x == leaf || x == y ? Expr{y, leaf} : Expr{x, y};
    }
    void add(U index, Expr e) {
        require(index == next && next < top, "invalid expression id");
        nodes[next++] = e;
    }
    U auxiliary(U x, U y) {
        auto e = join(x, y);
        if (e[1] == leaf)
            return e[0];
        require(next + 1 < top, "expression overflow");
        nodes[--top] = e;
        return top;
    }
    void roots() {
        while (!stack.empty()) {
            U u = stack.back();
            stack.pop_back();
            if (u & leaf) {
                if (u != leaf)
                    refs.push_back(u ^ leaf);
                continue;
            }
            if (seen[u])
                continue;
            seen[u] = true;
            touched.push_back(u);
            auto [x, y] = nodes[u];
            stack.push_back(x);
            stack.push_back(y);
        }
        for (auto u : touched)
            seen[u] = false;
        touched.clear();
        std::sort(refs.begin(), refs.end());
        auto last = std::unique(refs.begin(), refs.end());
        std::cout << '\t';
        for (auto i = refs.begin(); i != last; ++i) {
            if (i != refs.begin())
                std::cout << ',';
            std::cout << *i;
        }
        refs.clear();
    }
    void decl(View tag, Json d) {
        U n = number(d["name"]);
        require(n > 0 && n < names.size() && !declared[n], "bad declaration name");
        declared[n] = true;
        ++declarations;
        std::cout << n << '\t' << tag << '\t' << full(n);
        stack.push_back(expr(number(d["type"])));
        roots();
        if (tag == "def" || tag == "opaque" || tag == "thm") {
            stack.push_back(expr(number(d["value"])));
        }
        if (tag == "recs") {
            auto rules = d["rules"].get_array().value();
            for (Json rule : rules) {
                stack.push_back(expr(number(rule["rhs"])));
            }
        }
        roots();
        std::cout << '\n';
    }
    void expression(U id, Json j) {
        auto sub = [&](View k) { return expr(number(j[k])); };
        auto object = j.get_object().value();
        for (auto [k, d] : object) {
            if (k == "ie")
                continue;
            if (k == "const")
                add(id, {atom(number(d["name"])), leaf});
            else if (k == "bvar" || k == "strVal" || k == "natVal" || k == "sort")
                add(id, {leaf, leaf});
            else {
                j = d;
                if (k == "app")
                    add(id, join(sub("fn"), sub("arg")));
                else if (k == "lam" || k == "forallE")
                    add(id, join(sub("type"), sub("body")));
                else if (k == "letE")
                    add(id, join(auxiliary(sub("type"), sub("value")), sub("body")));
                else if (k == "proj")
                    add(id, join(atom(number(d["typeName"])), sub("struct")));
                else if (k == "mdata")
                    add(id, {sub("expr"), leaf});
                else
                    throw std::runtime_error("unknown expression: " + std::string(k));
            }
            return;
        }
        throw std::runtime_error("empty expression");
    }

  public:
    explicit Reader(std::string scratch) : seen(slots) {
        auto file = scratch + "/dag-XXXXXX";
        int fd = mkstemp(file.data());
        require(fd >= 0, "cannot create scratch");
        require(unlink(file.c_str()) == 0 && ftruncate(fd, length) == 0,
                "cannot size scratch");
        void *p = mmap(nullptr, length, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
        require(p != MAP_FAILED && close(fd) == 0, "cannot map scratch");
        nodes = static_cast<Expr *>(p);
    }
    ~Reader() { munmap(nodes, length); }
    void read(const std::string &line) {
        Json j = parser.parse(line).value();
        if (!metadata) {
            require(j["meta"]["format"]["version"].get_string().value() == "3.1.0",
                    "version");
            metadata = true;
        } else if (Json index; !j["ie"].get(index))
            expression(number(index), j);
        else if (!j["in"].get(index)) {
            require(number(index) == names.size() && names.size() < leaf, "bad name id");
            Json d;
            bool str = !j["str"].get(d);
            if (!str)
                d = j["num"].value();
            U pre = number(d["pre"]);
            require(pre < names.size(), "name forward reference");
            names.emplace_back(pre, str ? escaped(d["str"].get_string().value())
                                        : "#" + std::to_string(d["i"].get_uint64().value()));
            declared.push_back(false);
        } else if (!j["il"].get(index)) {
            require(number(index) == level++, "bad level id");
        } else {
            auto object = j.get_object().value();
            require(object.size() == 1, "bad declaration");
            ++records;
            for (auto [tag, d] : object) {
                if (tag == "inductive") {
                    for (auto part : {"types", "ctors", "recs"}) {
                        auto group = d[part].get_array().value();
                        for (Json e : group)
                            decl(part, e);
                    }
                } else if (tag == "thm" || tag == "def" || tag == "axiom" || tag == "quot" ||
                           tag == "opaque")
                    decl(tag, d);
                else
                    throw std::runtime_error("unknown declaration: " + std::string(tag));
            }
        }
    }
    void report(uint64_t lines, uint64_t bytes) const {
        std::cout.flush();
        std::cerr << "lines=" << lines << " bytes=" << bytes << " records=" << records
                  << " constants=" << declarations << " exprs=" << next
                  << " auxiliary=" << slots - top << " names=" << names.size() - 1
                  << " levels=" << level - 1 << '\n';
    }
};

int main(int argc, char **argv) {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::cout.exceptions(std::ios_base::badbit | std::ios_base::failbit);
    uint64_t lines = 0, bytes = 0;
    try {
        require(argc == 2, "usage: terms scratch-directory < export.ndjson > terms.tsv");
        Reader reader(argv[1]);
        std::string line;
        while (std::getline(std::cin, line)) {
            reader.read(line);
            bytes += line.size() + !std::cin.eof();
            if (++lines % 10000000 == 0)
                reader.report(lines, bytes);
        }
        require(lines > 0 && std::cin.eof(), "bad input");
        reader.report(lines, bytes);
    } catch (const std::exception &e) {
        std::cerr << "at line " << lines + 1 << ": " << e.what() << '\n';
        return 1;
    }
}
