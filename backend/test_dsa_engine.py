import random
from dsa_engine import *
fails = 0
def check(name, cond):
    global fails
    print(("PASS" if cond else "FAIL"), name); fails += (not cond)

da = DynamicArray()
for i in range(50): da.append(i)
check("DynamicArray grow+remove", len(da) == 50 and da.remove_at(0) == 0 and da.get(0) == 1 and len(da) == 49)
ll = LinkedList(); [ll.append(x) for x in "abc"]
check("LinkedList order", ll.to_list() == ["a", "b", "c"])
st = Stack(); [st.push(i) for i in range(3)]
check("Stack LIFO", st.pop() == 2 and st.peek() == 1 and st.pop() == 1 and st.pop() == 0 and st.pop() is None)
q = Queue(); [q.enqueue(i) for i in range(3)]
check("Queue FIFO", q.dequeue() == 0 and q.dequeue() == 1 and q.dequeue() == 2 and q.dequeue() is None)
ht = HashTable(4)
for i in range(100): ht.put(f"R{i}", i)
ht.put("R5", 555)
check("HashTable put/get/update/delete", ht.get("R42") == 42 and ht.get("R5") == 555 and ht.size == 100 and ht.delete("R42") and ht.get("R42") is None and not ht.delete("nope"))
keys = random.sample(range(1000), 200); bst = BST()
for k in keys: bst.insert(k, k * 2)
check("BST inorder sorted", [k for k, _ in bst.inorder()] == sorted(keys))
check("BST search", bst.search(keys[0])[0] == keys[0] * 2 and bst.search(-5)[0] is None)
for k in keys[:100]: bst.delete(k)
check("BST delete", [k for k, _ in bst.inorder()] == sorted(keys[100:]) and bst.size == 100)
data = [random.randint(0, 500) for _ in range(300)]
for name, f in SORTS.items():
    out, c, s = f(data); check(f"{name} sort correct", out == sorted(data) and c > 0)
check("sorts handle empty/1", all(f([])[0] == [] and f([7])[0] == [7] for f in SORTS.values()))
recs = [{"roll": r} for r in data]
out, _, _ = merge_sort(recs, key=lambda x: x["roll"])
check("sort with key", [x["roll"] for x in out] == sorted(data))
srt = sorted(set(data))
check("linear search", linear_search(data, data[10])[0] != -1 and linear_search(data, 9999)[0] == -1)
check("binary search", binary_search(srt, srt[17])[0] == 17 and binary_search(srt, 9999)[0] == -1 and binary_search(srt, srt[17])[1] <= 10)
ix = StudentIndex()
for i in range(5): ix.add({"roll_no": f"BS-{i}", "name": f"S{i}"})
check("StudentIndex add/find", ix.find_fast("BS-3")["name"] == "S3" and ix.bst.search("BS-3")[0]["name"] == "S3")
check("StudentIndex remove+undo stack", ix.remove("BS-3")["name"] == "S3" and ix.find_fast("BS-3") is None and ix.undo.peek()[0] == "delete")
print("\nRESULT:", "ALL PASSED" if not fails else f"{fails} FAILED")
