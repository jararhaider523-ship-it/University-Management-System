"""
dsa_engine.py - Manual Data Structures for the University Management System.
Sab kuch scratch se bana hai (sirf basic Python list ko fixed storage ke tor par
use kiya gaya hai, built-in dict/deque/sorted() use nahi kiye).
SQLite = permanent storage. Ye engine = in-memory indexing aur algorithms.
"""

# ---------- 1. Dynamic Array (student records) ----------
class DynamicArray:
    """Capacity khatam hone par double ho jati hai (amortized O(1) append)."""
    def __init__(self):
        self.cap, self.size = 4, 0
        self.data = [None] * self.cap
    def append(self, item):
        if self.size == self.cap:                 # full -> resize
            self.cap *= 2
            new = [None] * self.cap
            for i in range(self.size): new[i] = self.data[i]
            self.data = new
        self.data[self.size] = item; self.size += 1
    def get(self, i):
        if not 0 <= i < self.size: raise IndexError("index out of range")
        return self.data[i]
    def remove_at(self, i):                       # O(n): baqi elements shift
        item = self.get(i)
        for j in range(i, self.size - 1): self.data[j] = self.data[j + 1]
        self.size -= 1; self.data[self.size] = None
        return item
    def to_list(self): return [self.data[i] for i in range(self.size)]
    def __len__(self): return self.size

# ---------- 2. Linked List (student history) ----------
class _Node:
    def __init__(self, val): self.val, self.next = val, None

class LinkedList:
    """Har student ki history (admitted, updated, fee paid...) ek ke baad ek."""
    def __init__(self): self.head = self.tail = None; self.size = 0
    def append(self, val):                        # O(1) tail pointer ki wajah se
        n = _Node(val)
        if self.tail: self.tail.next = n
        else: self.head = n
        self.tail = n; self.size += 1
    def to_list(self):
        out, cur = [], self.head
        while cur: out.append(cur.val); cur = cur.next
        return out

# ---------- 3. Stack (undo) - LIFO ----------
class Stack:
    def __init__(self): self.top = None; self.size = 0
    def push(self, val):
        n = _Node(val); n.next = self.top; self.top = n; self.size += 1
    def pop(self):
        if not self.top: return None             # khali stack
        n = self.top; self.top = n.next; self.size -= 1
        return n.val
    def peek(self): return self.top.val if self.top else None
    def to_list(self):                            # top pehle
        out, cur = [], self.top
        while cur: out.append(cur.val); cur = cur.next
        return out

# ---------- 4. Queue (admission requests) - FIFO ----------
class Queue:
    def __init__(self): self.head = self.tail = None; self.size = 0
    def enqueue(self, val):
        n = _Node(val)
        if self.tail: self.tail.next = n
        else: self.head = n
        self.tail = n; self.size += 1
    def dequeue(self):
        if not self.head: return None
        n = self.head; self.head = n.next
        if not self.head: self.tail = None
        self.size -= 1
        return n.val
    def to_list(self):
        out, cur = [], self.head
        while cur: out.append(cur.val); cur = cur.next
        return out

# ---------- 5. Hash Table (roll-number lookup, O(1) average) ----------
class HashTable:
    """Separate chaining: har bucket ek chhoti list hai."""
    def __init__(self, buckets=16):
        self.n = buckets; self.buckets = [[] for _ in range(buckets)]; self.size = 0
    def _hash(self, key):
        h = 5381
        for ch in str(key): h = (h * 33 + ord(ch)) % 1000003   # djb2 hash
        return h % self.n
    def put(self, key, val):
        b = self.buckets[self._hash(key)]
        for pair in b:
            if pair[0] == key: pair[1] = val; return
        b.append([key, val]); self.size += 1
    def get(self, key):
        for k, v in self.buckets[self._hash(key)]:
            if k == key: return v
        return None
    def delete(self, key):
        b = self.buckets[self._hash(key)]
        for i, pair in enumerate(b):
            if pair[0] == key: b.pop(i); self.size -= 1; return True
        return False

# ---------- 6. Binary Search Tree (search by roll number) ----------
class _TNode:
    def __init__(self, key, val): self.key, self.val, self.l, self.r = key, val, None, None

class BST:
    def __init__(self): self.root = None; self.size = 0
    def insert(self, key, val):
        if not self.root: self.root = _TNode(key, val); self.size += 1; return
        cur = self.root
        while True:
            if key == cur.key: cur.val = val; return
            side = 'l' if key < cur.key else 'r'
            nxt = getattr(cur, side)
            if nxt is None:
                setattr(cur, side, _TNode(key, val)); self.size += 1; return
            cur = nxt
    def search(self, key):
        cur, steps = self.root, 0
        while cur:
            steps += 1
            if key == cur.key: return cur.val, steps
            cur = cur.l if key < cur.key else cur.r
        return None, steps
    def delete(self, key):
        self.root, removed = self._del(self.root, key)
        if removed: self.size -= 1
        return removed
    def _del(self, n, key):
        if not n: return None, False
        if key < n.key: n.l, r = self._del(n.l, key); return n, r
        if key > n.key: n.r, r = self._del(n.r, key); return n, r
        if not n.l: return n.r, True
        if not n.r: return n.l, True
        s = n.r
        while s.l: s = s.l                        # inorder successor
        n.key, n.val = s.key, s.val
        n.r, _ = self._del(n.r, s.key)
        return n, True
    def inorder(self):                            # sorted order
        out = []
        def go(n):
            if n: go(n.l); out.append((n.key, n.val)); go(n.r)
        go(self.root); return out

# ---------- 7. Searching ----------
def linear_search(arr, target, key=lambda x: x):
    """Return (index, comparisons). Unsorted data par bhi chalta hai."""
    for i in range(len(arr)):
        if key(arr[i]) == target: return i, i + 1
    return -1, len(arr)

def binary_search(arr, target, key=lambda x: x):
    """Sirf SORTED data par. Har step mein aadha data khatam."""
    lo, hi, c = 0, len(arr) - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2; c += 1; k = key(arr[mid])
        if k == target: return mid, c
        if k < target: lo = mid + 1
        else: hi = mid - 1
    return -1, c

# ---------- 8. Sorting (sab (sorted_list, comparisons, swaps) return karte hain) ----------
def bubble_sort(arr, key=lambda x: x):
    a, c, s = list(arr), 0, 0
    for i in range(len(a) - 1):
        swapped = False
        for j in range(len(a) - 1 - i):
            c += 1
            if key(a[j]) > key(a[j + 1]): a[j], a[j + 1] = a[j + 1], a[j]; s += 1; swapped = True
        if not swapped: break
    return a, c, s

def selection_sort(arr, key=lambda x: x):
    a, c, s = list(arr), 0, 0
    for i in range(len(a) - 1):
        m = i
        for j in range(i + 1, len(a)):
            c += 1
            if key(a[j]) < key(a[m]): m = j
        if m != i: a[i], a[m] = a[m], a[i]; s += 1
    return a, c, s

def insertion_sort(arr, key=lambda x: x):
    a, c, s = list(arr), 0, 0
    for i in range(1, len(a)):
        cur, j = a[i], i - 1
        while j >= 0:
            c += 1
            if key(a[j]) > key(cur): a[j + 1] = a[j]; s += 1; j -= 1
            else: break
        a[j + 1] = cur
    return a, c, s

def merge_sort(arr, key=lambda x: x):
    stats = [0, 0]
    def ms(a):
        if len(a) <= 1: return a
        mid = len(a) // 2; L, R = ms(a[:mid]), ms(a[mid:]); out, i, j = [], 0, 0
        while i < len(L) and j < len(R):
            stats[0] += 1
            if key(L[i]) <= key(R[j]): out.append(L[i]); i += 1
            else: out.append(R[j]); j += 1
            stats[1] += 1
        while i < len(L): out.append(L[i]); i += 1; stats[1] += 1
        while j < len(R): out.append(R[j]); j += 1; stats[1] += 1
        return out
    return ms(list(arr)), stats[0], stats[1]

SORTS = {"bubble": bubble_sort, "selection": selection_sort,
         "insertion": insertion_sort, "merge": merge_sort}

# ---------- Student index: SQLite ke saath in-memory sync ----------
class StudentIndex:
    """DB se load hone ke baad Array + HashTable + BST ek saath update hote hain."""
    def __init__(self):
        self.array, self.hash, self.bst = DynamicArray(), HashTable(), BST()
        self.history, self.undo, self.admissions = {}, Stack(), Queue()
    def add(self, s, record=True):
        self.array.append(s); self.hash.put(s["roll_no"], s); self.bst.insert(s["roll_no"], s)
        if record:
            self.history.setdefault(s["roll_no"], LinkedList()).append("Admitted")
            self.undo.push(("add", s["roll_no"]))
    def remove(self, roll_no, record=True):
        for i in range(len(self.array)):
            if self.array.get(i)["roll_no"] == roll_no:
                s = self.array.remove_at(i); self.hash.delete(roll_no); self.bst.delete(roll_no)
                if record: self.undo.push(("delete", s))
                return s
        return None
    def find_fast(self, roll_no): return self.hash.get(roll_no)
