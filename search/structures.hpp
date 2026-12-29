// The data structures we wrote ourselves: stack, top-K heap, AVL tree.
#pragma once
#include <algorithm>
#include <memory>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

// Last in, first out. Used to read queries with brackets.
template <class T>
class Stack {
    std::vector<T> items;

public:
    bool empty() const { return items.empty(); }
    void push(T item) { items.push_back(std::move(item)); }
    const T& top() const {
        if (empty()) throw std::runtime_error("stack is empty");
        return items.back();
    }
    T pop() {
        if (empty()) throw std::runtime_error("stack is empty");
        T item = std::move(items.back());
        items.pop_back();
        return item;
    }
};

struct Hit {
    double score;
    int id;
};

// Higher score wins. On a tie, the smaller id wins, so results never depend on luck.
inline bool better(const Hit& a, const Hit& b) {
    return a.score != b.score ? a.score > b.score : a.id < b.id;
}

// Keeps the best K. The WORST of them sits at the root, so a new hit is compared with one item only.
class TopK {
    std::vector<Hit> heap;
    size_t k;

    void up(size_t i) {
        while (i > 0 && better(heap[(i - 1) / 2], heap[i])) {
            std::swap(heap[i], heap[(i - 1) / 2]);
            i = (i - 1) / 2;
        }
    }
    void down(size_t i) {
        while (true) {
            size_t worst = i;
            for (size_t child : {2 * i + 1, 2 * i + 2})
                if (child < heap.size() && better(heap[worst], heap[child])) worst = child;
            if (worst == i) return;
            std::swap(heap[i], heap[worst]);
            i = worst;
        }
    }

public:
    explicit TopK(size_t size) : k(size) {}

    void add(Hit hit) {
        if (heap.size() < k) {
            heap.push_back(hit);
            up(heap.size() - 1);
        } else if (k > 0 && better(hit, heap[0])) {
            heap[0] = hit;
            down(0);
        }
    }

    // Take the worst out each time, then reverse: best first.
    std::vector<Hit> sorted() {
        std::vector<Hit> out;
        while (!heap.empty()) {
            out.push_back(heap[0]);
            heap[0] = heap.back();
            heap.pop_back();
            down(0);
        }
        std::reverse(out.begin(), out.end());
        return out;
    }
};

// A binary search tree that keeps itself balanced. Key: (date, id).
class DateTree {
    using Key = std::pair<std::string, int>;
    struct Node {
        Key key;
        int height = 1;
        std::unique_ptr<Node> left, right;
        explicit Node(Key k) : key(std::move(k)) {}
    };
    using Link = std::unique_ptr<Node>;
    Link root;

    static int height(const Link& n) { return n ? n->height : 0; }
    static int balance(const Link& n) { return height(n->left) - height(n->right); }
    static void update(Node& n) { n.height = 1 + std::max(height(n.left), height(n.right)); }

    static void rotateRight(Link& top) {
        Link up = std::move(top->left);
        top->left = std::move(up->right);
        update(*top);
        up->right = std::move(top);
        top = std::move(up);
        update(*top);
    }
    static void rotateLeft(Link& top) {
        Link up = std::move(top->right);
        top->right = std::move(up->left);
        update(*top);
        up->left = std::move(top);
        top = std::move(up);
        update(*top);
    }
    static void insert(Link& n, Key key) {
        if (!n) {
            n = std::make_unique<Node>(std::move(key));
            return;
        }
        if (key == n->key) return;
        Link& side = key < n->key ? n->left : n->right;
        insert(side, std::move(key));
        update(*n);
        if (balance(n) > 1) {
            if (balance(n->left) < 0) rotateLeft(n->left);
            rotateRight(n);
        } else if (balance(n) < -1) {
            if (balance(n->right) > 0) rotateRight(n->right);
            rotateLeft(n);
        }
    }
    // Skip a side when every date there must be outside the range.
    static void collect(const Link& n, const std::string& from, const std::string& to, std::vector<int>& out) {
        if (!n) return;
        const std::string& date = n->key.first;
        if (date >= from) collect(n->left, from, to, out);
        if (date >= from && date <= to) out.push_back(n->key.second);
        if (date <= to) collect(n->right, from, to, out);
    }

public:
    void add(const std::string& date, int id) { insert(root, {date, id}); }
    int height() const { return height(root); }
    // Ids with from <= date <= to, smallest id first.
    std::vector<int> range(const std::string& from, const std::string& to) const {
        std::vector<int> ids;
        collect(root, from, to, ids);
        std::sort(ids.begin(), ids.end());
        return ids;
    }
};
