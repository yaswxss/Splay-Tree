import random
import time
import statistics
import sys

sys.setrecursionlimit(30000)


class SplayNode:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.parent = None


class SplayTree:
    def __init__(self):
        self.root = None
        self.ops_count = 0

    def _reset_ops(self):
        self.ops_count = 0

    def _update_ops(self, count=1):
        self.ops_count += count

    def _rotate_right(self, x):
        y = x.left
        if y:
            x.left = y.right
            if y.right:
                y.right.parent = x
            y.parent = x.parent
        if not x.parent:
            self.root = y
        elif x == x.parent.right:
            x.parent.right = y
        else:
            x.parent.left = y
        if y:
            y.right = x
        x.parent = y
        self._update_ops()

    def _rotate_left(self, x):
        y = x.right
        if y:
            x.right = y.left
            if y.left:
                y.left.parent = x
            y.parent = x.parent
        if not x.parent:
            self.root = y
        elif x == x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y
        if y:
            y.left = x
        x.parent = y
        self._update_ops()

    def _splay(self, x):
        while x.parent:
            if not x.parent.parent:
                if x == x.parent.left:
                    self._rotate_right(x.parent)
                else:
                    self._rotate_left(x.parent)
            elif x == x.parent.left and x.parent == x.parent.parent.left:
                self._rotate_right(x.parent.parent)
                self._rotate_right(x.parent)
            elif x == x.parent.right and x.parent == x.parent.parent.right:
                self._rotate_left(x.parent.parent)
                self._rotate_left(x.parent)
            elif x == x.parent.right and x.parent == x.parent.parent.left:
                self._rotate_left(x.parent)
                self._rotate_right(x.parent)
            else:
                self._rotate_right(x.parent)
                self._rotate_left(x.parent)

    def insert(self, key):
        self._reset_ops()
        start_time = time.perf_counter()

        if not self.root:
            self.root = SplayNode(key)
            end_time = time.perf_counter()
            return self.ops_count, end_time - start_time

        node = self.root
        parent = None
        while node:
            parent = node
            self._update_ops()
            if key < node.key:
                node = node.left
            elif key > node.key:
                node = node.right
            else:
                self._splay(node)
                end_time = time.perf_counter()
                return self.ops_count, end_time - start_time

        new_node = SplayNode(key)
        new_node.parent = parent
        if key < parent.key:
            parent.left = new_node
        else:
            parent.right = new_node
        self._splay(new_node)

        end_time = time.perf_counter()
        return self.ops_count, end_time - start_time

    def find(self, key):
        self._reset_ops()
        start_time = time.perf_counter()

        node = self.root
        last = None

        while node:
            last = node
            self._update_ops()
            if key < node.key:
                node = node.left
            elif key > node.key:
                node = node.right
            else:
                self._splay(node)
                end_time = time.perf_counter()
                return self.ops_count, end_time - start_time

        if last:
            self._splay(last)

        end_time = time.perf_counter()
        return self.ops_count, end_time - start_time

    def delete(self, key):
        self._reset_ops()
        start_time = time.perf_counter()

        node = self.root
        while node:
            self._update_ops()
            if key < node.key:
                node = node.left
            elif key > node.key:
                node = node.right
            else:
                break

        if not node:
            end_time = time.perf_counter()
            return self.ops_count, end_time - start_time

        self._splay(node)

        left_sub = node.left
        right_sub = node.right

        if left_sub:
            left_sub.parent = None
        if right_sub:
            right_sub.parent = None

        if not left_sub:
            self.root = right_sub
        else:
            max_left = left_sub
            while max_left.right:
                self._update_ops()
                max_left = max_left.right
            self._splay(max_left)
            max_left.right = right_sub
            if right_sub:
                right_sub.parent = max_left
            self.root = max_left

        end_time = time.perf_counter()
        return self.ops_count, end_time - start_time

    def inorder_traversal(self, node=None, result=None):
        if result is None:
            result = []
        if node is None:
            node = self.root

        stack = []
        current = node

        while stack or current:
            while current:
                stack.append(current)
                current = current.left
            current = stack.pop()
            result.append(current.key)
            current = current.right

        return result

    def get_height(self, node=None):
        if node is None:
            node = self.root
        if node is None:
            return 0

        stack = [(node, 1)]
        max_height = 0
        while stack:
            n, h = stack.pop()
            if n:
                max_height = max(max_height, h)
                if n.left:
                    stack.append((n.left, h + 1))
                if n.right:
                    stack.append((n.right, h + 1))
        return max_height


def run_detailed_experiment():

    random.seed(42)
    data = [random.randint(1, 100000) for _ in range(10000)]
    print(f"\n[1] Сгенерирован массив из {len(data)} случайных целых чисел")

    tree = SplayTree()

    insert_ops = []
    insert_times = []

    for i, val in enumerate(data):
        ops, t = tree.insert(val)
        insert_ops.append(ops)
        insert_times.append(t)
        if (i + 1) % 2000 == 0:
            print(f"Вставлено {i + 1}/{len(data)} элементов...")

    print(f"Вставка завершена. Всего элементов: {len(tree.inorder_traversal())}")

    search_vals = random.sample(data, 100)
    search_ops = []
    search_times = []

    for val in search_vals:
        ops, t = tree.find(val)
        search_ops.append(ops)
        search_times.append(t)

    print(f"Поиск завершен. Найдено элементов: {len(search_vals)}")

    del_vals = random.sample(data, 1000)
    del_ops = []
    del_times = []

    for val in del_vals:
        ops, t = tree.delete(val)
        del_ops.append(ops)
        del_times.append(t)

    print(f"Удаление завершено.")

    avg_ops_insert = statistics.mean(insert_ops)
    avg_ops_search = statistics.mean(search_ops)
    avg_ops_delete = statistics.mean(del_ops)

    avg_time_insert_us = statistics.mean([t * 1_000_000 for t in insert_times])
    avg_time_search_us = statistics.mean([t * 1_000_000 for t in search_times])
    avg_time_delete_us = statistics.mean([t * 1_000_000 for t in del_times])

    print("Операция Вставка (n=10000) Поиск (n=100) Удаление (n=1000)")
    print(f"Среднее количество операций {avg_ops_insert:} {avg_ops_search:} {avg_ops_delete}")
    print(f"Среднее время (мкс){avg_time_insert_us} {avg_time_search_us} {avg_time_delete_us}")
    n = 10000
    log2n = n.bit_length() - 1
    print(f"\nlog₂({n}) ≈ {log2n}")

    with open("splay_tree_results.txt", "w", encoding="utf-8") as f:
        f.write("Результаты эксперимента Splay Tree\n")
        f.write(f"Размер данных: {n}\n\n")
        f.write("Средние значения:\n")
        f.write(f"  Вставка:  {avg_ops_insert:.2f} операций, {avg_time_insert_us:.2f} мкс\n")
        f.write(f"  Поиск:    {avg_ops_search:.2f} операций, {avg_time_search_us:.2f} мкс\n")
        f.write(f"  Удаление: {avg_ops_delete:.2f} операций, {avg_time_delete_us:.2f} мкс\n")

    print("\nРезультаты сохранены в файл 'splay_tree_results.txt'")


if __name__ == "__main__":
    run_detailed_experiment()