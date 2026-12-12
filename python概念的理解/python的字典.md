# Python 字典（dict）核心原理

> **一句话**：dict 底层是哈希表，用键直接定位值，查找 / 插入 / 删除的平均时间复杂度都是 **O(1)**；3.6 起 CPython 换成 **compact dict**，把“稀疏索引”和“密集 entries”拆开，既省内存又天然保序。

## 一、本质：哈希表

- 底层是一个哈希表，通过键直接定位到值，查找、插入、删除的**平均**时间复杂度都是 O(1)。
- 键必须是**不可变类型**（更准确地说：必须是**可哈希**的），因为哈希值必须固定不变。

### 1.1 创建、读取与推导式

```python
# 创建
user = {"name": "Alice", "age": 30, "city": "Beijing"}
user = dict(name="Alice", age=30, city="Beijing")

# 读取：key 不存在时 get 返回默认值，不会抛异常
user["name"]              # "Alice"
user.get("phone", "N/A")  # "N/A"

# 字典推导式
squares = {x: x**2 for x in range(10)}
```

## 二、从哈希表到 compact dict

### 2.1 3.5 及之前：经典开放寻址

3.5 之前，字典的实现是经典的开放寻址哈希表：一整块数组，每个 entry 直接存 **hash 值**和 **key、value 两个指针**。数组里必须留出大量空槽来降低冲突，所以内存浪费明显。

### 2.2 3.6+：compact dict

3.6 开始换成 **compact dict** 实现。核心是把数据拆成两部分：

1. 一个**稀疏的 indices 索引数组**，只存 entry 在密集数组中的下标；
2. 一个**密集的 entries 数组**，按插入顺序紧凑排列所有 key-value 对。

查找时，先对 key 做哈希算出 indices 中的位置，取出下标，再到 entries 数组中定位：

```text
key = "age"
hash("age") % 8 = 2  -->  indices[2] = 1  -->  entries[1] = (hash, "age", 30)
```

也就是说，indices 是**稀疏**的，槽位里只存下标；entries 是**密集**的，按插入顺序存放 `(hash, key, value)`。

这样设计带来三个好处：

- entries 连续存放、没有空洞，**内存更省**（indices 每个槽只占 1~8 字节，而旧方案每个槽固定 24 字节）；
- entries 按插入顺序追加，**天然有序**，3.7 起“字典保持插入顺序”正式成为语言规范；
- 遍历时直接走 entries，不用跳过空槽。

## 三、冲突解决：开放寻址，不是拉链法

Python 用的是**开放寻址法**，不是拉链法。如果两个 key 哈希到同一个位置，就按固定的探测序列往后找空位。

| 方案 | 做法 | 代表实现 |
| --- | --- | --- |
| 拉链法 | 数组每个位置挂一个链表（或红黑树），冲突了就往链表后面挂 | Java 的 HashMap |
| 开放寻址法 | 所有元素都直接存在数组里；算出的位置被占了，就按探测序列去数组的其他空位找地方存 | CPython 的 dict |

### 3.1 带扰动的伪随机探测

CPython 用的探测公式不是简单的线性探测，而是带了一个扰动值来减少聚集：

```c
perturb >>= 5;
idx = (5 * idx + perturb + 1) % size;
```

这是 `dictobject.c` 中 `lookdict` 函数的核心逻辑。它不是简单的 `idx = (idx + 1) % size`（线性探测，容易产生“一次聚集”），而是一种伪随机探测：

- `perturb >>= 5`：每次探测时把扰动值右移 5 位（相当于除以 32），扰动值会逐渐衰减，初始哈希的**高位比特**会逐步影响低位；
- `idx = (5 * idx + perturb + 1) % size`：结合当前索引（乘 5 跳跃）、扰动值和固定步长 1。

实际代码里因为 size 一定是 2 的幂，`% size` 被写成等价的 `& mask`：

```c
i = mask & (i * 5 + perturb + 1);
```

通过引入初始哈希值的高位特征（perturb），极大地打散了冲突，避免大量 key 挤在一个区域（二次聚集），使探测序列更均匀。

## 四、扩容机制

四个关键点：

1. **装载因子**（Load Factor）= 已使用的槽位 / 总槽位数。
2. **阈值 2/3**：装载因子超过 2/3 时，哈希冲突的概率急剧上升，探测效率大幅下降，此时触发扩容。
3. **容量翻倍**：新容量通常是已使用元素数量的 2 倍（并向上取整到 2 的幂，如 8、16、32、64……）。
4. **重新哈希**（Rehash）：扩容时不是简单复制数据——size 变了，所有 key 的 `% size` 结果都会变，必须遍历旧数组，重新计算位置并插入新数组，旧数组随后被释放。

实际观察一下扩容节奏（Python 3.13）：

```python
import sys

d = {}
prev = sys.getsizeof(d)
for i in range(200):
    d[i] = i
    size = sys.getsizeof(d)
    if size != prev:
        print(f"len={len(d):>3}  sizeof={size}")
        prev = size
```

```text
len=  1  sizeof=224
len=  6  sizeof=352
len= 11  sizeof=632
len= 22  sizeof=1168
len= 43  sizeof=2264
len= 86  sizeof=4688
len=171  sizeof=9304
```

6、11、22、43、86、171 正好是 8、16、32、64、128、256 个槽位的 2/3，之后每个档位都翻倍。

## 五、合并与键的约束

### 5.1 用 `|` 和 `|=` 合并（3.9+）

可用 `|` 和 `|=` 合并字典，比 `update` 更直观：

```python
defaults = {"color": "red", "size": 10}
overrides = {"size": 20, "weight": "bold"}
merged = defaults | overrides   # {"color": "red", "size": 20, "weight": "bold"}
```

右侧的键覆盖左侧，原字典不被修改；`|=` 则是原地更新。

### 5.2 key 必须可哈希

字典的 key 必须是不可变类型，否则直接报错（`TypeError: unhashable type`）。因为一旦 key 被修改，哈希值就变了，原来的位置再也找不到它，整个哈希表就乱了。

元组可以做 key，但元组里只要含 list 这类可变对象，一样不行。

### 5.3 keys() 支持集合运算

```python
a = {"x": 1, "y": 2, "z": 3}
b = {"y": 20, "z": 30, "w": 40}

a.keys() & b.keys()   # {'y', 'z'}，交集
a.keys() - b.keys()   # {'x'}，差集
a.keys() | b.keys()   # {'x', 'y', 'z', 'w'}，并集
```

注意结果都是 `set`，不是 `dict_keys`。

## 六、3.7 之后字典有序了，OrderedDict 还有什么意义？

OrderedDict 多了两个普通 dict 没有的能力：

1. **`move_to_end` 方法**：可以把某个 key 移到头部或尾部，用来做 LRU 缓存很方便。
2. **相等性比较规则不同**：两个 OrderedDict 比较时会考虑元素顺序；普通 dict 只对比 key 和 value 是否一致，不管顺序。

```python
from collections import OrderedDict

d1 = OrderedDict([("a", 1), ("b", 2)])
d2 = OrderedDict([("b", 2), ("a", 1)])
print(d1 == d2)                              # False，顺序不同

print({"a": 1, "b": 2} == {"b": 2, "a": 1})  # True，普通 dict 不看顺序

d1.move_to_end("a")                          # 把 "a" 移到末尾
print(d1)                                    # OrderedDict([('b', 2), ('a', 1)])
```

所以：只是需要“记住插入顺序”，普通 dict 就够了；业务逻辑强依赖**顺序本身参与比较**，或者需要频繁把某个 key 移到头 / 尾，OrderedDict 依然是更合适的选择。

## 七、扩容时所有请求都得等着吗？能不能像 Redis 那样渐进式 rehash？

**CPython 是一次性扩容，不支持渐进式 rehash。**

CPython 的字典扩容是一次性完成的，所有 entry 会在一次操作中重新哈希并插入到新数组。对于百万级的字典，扩容那一下可能会有几毫秒的卡顿。

Redis 之所以用渐进式 rehash，是因为它是单线程服务客户端，不能容忍长时间的阻塞。

Python 字典通常在单个进程内使用，偶尔卡顿一下影响不大，且一次性扩容实现起来也简单得多。

业务上确实对延迟敏感，可以预估数据量，一次性把字典构造好。一个常见做法是用 `dict.fromkeys(range(n))` 先把表撑到目标规模，再删掉占位键——删除不会触发缩容，容量会保留下来：

```python
import sys

d = dict.fromkeys(range(1000))   # 撑大
for k in list(d):
    del d[k]                     # 删空，但容量保留
print(sys.getsizeof(d))          # 36952，仍是 1000 规模的表
```

注意这个技巧只适合能接受“先占位再删除”的场景，否则直接一次性构造好字典（如 `dict(zip(keys, values))`）更简单。

---

## 速查

| 问题 | 结论 |
| --- | --- |
| 底层结构 | 哈希表 + 开放寻址（3.6+ 为 compact dict：稀疏 indices + 密集 entries） |
| 平均复杂度 | 查找 / 插入 / 删除都是 O(1) |
| 冲突处理 | 带 perturb 扰动的伪随机探测，不是拉链法 |
| 扩容时机 | 装载因子超过 2/3 |
| 扩容方式 | 一次性 rehash，容量翻倍并向上取整到 2 的幂 |
| key 的要求 | 可哈希（不可变），否则 `TypeError` |
| 顺序 | 3.7+ 语言层面保证插入顺序 |
| 何时用 OrderedDict | 需要 `move_to_end`，或要求顺序参与相等性比较 |

