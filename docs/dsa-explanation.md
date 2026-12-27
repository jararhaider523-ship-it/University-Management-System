# DSA used in the project (all in backend/dsa_engine.py, written from scratch)
| Structure | Used for | Complexity |
|---|---|---|
| Dynamic Array | student record list (doubles capacity) | append O(1) amortized |
| Linked List | per-student history | append O(1) |
| Stack | undo of add/update/delete | push/pop O(1) |
| Queue | admission requests, first come first served | enqueue/dequeue O(1) |
| Hash Table (chaining) | instant roll-number lookup | O(1) average |
| BST | roll-number search, sorted traversal | O(log n) avg, O(n) worst |
| Linear / Binary Search | DSA Lab | O(n) / O(log n), binary needs sorted data |
| Bubble, Selection, Insertion, Merge Sort | DSA Lab sorting with comparison/swap counts | O(n²), O(n²), O(n²), O(n log n) |
SQLite stores data permanently; the engine rebuilds its indexes from SQLite at startup.
