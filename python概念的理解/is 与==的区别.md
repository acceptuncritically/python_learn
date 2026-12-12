# Python 3 中 is 与 == 的区别

> 说明：文中提到的"缓存 / 驻留"策略都是 **CPython 的实现细节**，PyPy、Jython 等实现的行为可能完全不同，写代码时不要依赖。

## 一、核心区别：比地址 vs 比值

- `is` 比较的是**内存地址**，底层比的是 `id()` 的返回值。
- `==` 比较的是**值**，底层调用的是对象的 `__eq__` 方法。

| 运算符 | 比较内容 | 底层机制 | 能否被重写 |
| --- | --- | --- | --- |
| `is` | 是不是同一个对象（地址是否相同） | 指针比较，等价于 `id(a) == id(b)` | 不能 |
| `==` | 值是否相等 | 调用对象的 `__eq__` | 可以 |

```python
a = [1, 2, 3]
b = a
c = [1, 2, 3]

print(a is b)  # True，a 和 b 指向同一个列表对象
print(a == b)  # True
print(a is c)  # False，c 是新建的列表，地址不同
print(a == c)  # True，内容一模一样
```

## 二、CPython 的缓存策略（实现细节，PyPy / Jython 可能完全不同）

### 2.1 小整数缓存

CPython 启动时会预先创建 **-5 ~ 256** 范围内的所有整数对象，放在一个数组里复用。在这个范围内，不管在哪里写，拿到的都是同一个对象：

```python
a = 256
b = 256
print(a is b)  # True，命中缓存

a = int("257")
b = int("257")
print(a is b)  # False，超出缓存范围，各自创建了新对象
```

> **注意**：如果直接写 `a = 257`、`b = 257`，在同一个 `.py` 文件里 `a is b` 反而是 `True`。这不是小整数缓存，而是**编译期常量合并**——同一个代码块里相同的常量，在 `co_consts` 里只存一份。只有在 REPL 里（每行单独编译）或者运行时构造（如 `int("257")`），才能看到两个不同的对象。

### 2.2 字符串驻留

CPython 会自动驻留"长得像标识符"的短字符串（只包含字母、数字、下划线，且不以数字开头）：
在同一行赋值时，cpython编译器会做优化，把它们当成同一个对象，会共享引用
```python
x = "hello"
y = "hello"
print(x is y)  # True，驻留了

x = "hello world"
y = " ".join(["hello", "world"])   # 运行时拼出来的新字符串
print(x is y)  # False，含空格不驻留
```

> **注意**：同样地，`x = "hello world"`、`y = "hello world"` 在同一个 `.py` 文件里是 `True`（常量合并），在 REPL 里才是 `False`。想验证"不驻留"，让字符串在运行时生成最可靠。

## 三、`__eq__` 的工作机制

`==` 的行为由对象的 `__eq__` 决定。Python 默认的 `__eq__`（`object.__eq__`）本质上就是身份比较——只有是同一个对象时才返回 `True`，等价于 `is`。

Python 的**内置类型**（`list`、`dict`、`str`、`int` ……）都重写了 `__eq__`，所以它们的 `==` 比的是内容；而**自定义的类**默认没有重写，`==` 就退化成了 `is`，必须自己重写 `__eq__`，才能把 `==` 和 `is` 分开。

```python
a = [1, 2, 3]
b = [1, 2, 3]
print(a is b)  # False（地址不同，是两个独立对象）
print(a == b)  # True （值相同，因为 list 重写了 __eq__ 比较内容）
```

```python
class Person:
    pass

p1 = Person()
p2 = Person()
print(p1 is p2)  # False（地址不同）
print(p1 == p2)  # False（没重写 __eq__，默认比较 id()，等价于 is）
```

```python
class Person:
    def __init__(self, name):
        self.name = name

    def __eq__(self, other):
        return self.name == other.name  # 自定义逻辑：只要名字一样就算相等

p1 = Person("张三")
p2 = Person("张三")
print(p1 is p2)  # False（地址肯定不同）
print(p1 == p2)  # True （按自定义逻辑，名字相同）
```

> **注：重写 `__eq__` 会使对象变成不可哈希。** Python 规定：如果两个对象相等，它们的哈希值必须一样。所以自定义 `__eq__` 时，Python 会自动把 `__hash__` 设为 `None`，这个对象就没法放进 `set`，也不能做 `dict` 的 key 了。这时要自己重写 `__hash__`。

## 四、怎么解决"重写了 `__eq__` 就放不进 set"

保证 `__hash__` 的实现必须跟 `__eq__` 的判断逻辑一致。例如：`__eq__` 按 `uid` 比较，那 `__hash__` 就 `return hash(self.uid)`；如果用多个字段做相等判断，通常的做法是把这些字段组成 tuple 再取 hash。

多字段比较：

```python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    # 1. 重写 __eq__：x 和 y 都相等才返回 True
    def __eq__(self, other):
        if isinstance(other, Point):
            return self.x == other.x and self.y == other.y
        return False

    # 2. 重写 __hash__：把 x 和 y 组成 tuple，再用内置函数 hash
    def __hash__(self):
        return hash((self.x, self.y))


p1 = Point(1, 2)
p2 = Point(1, 2)
p3 = Point(2, 1)

print(p1 == p2)               # True
print(hash(p1) == hash(p2))   # True

# 实际应用：作为字典的 key
point_dict = {p1: "位置A"}
print(point_dict[p2])
# 结果："位置A"。因为用 p2 去查，它和 p1 相等且哈希一致，成功找到了。
```

## 五、None 的比较为什么要用 `is`

1. `None` 是一个**全局单例对象**，所有赋值为 `None` 的变量都指向同一个地址，`is None` 就是一次指针比较，最快也最准。
2. `== None` 也能用，但有两个问题：
    - 会走 `__eq__` 的方法调用链，多了函数调用开销；
    - 如果对象的 `__eq__` 实现有 bug，或者覆盖了跟 `None` 的比较逻辑，结果就不可靠。

```python
class Weird:
    def __eq__(self, other):
        return True

w = Weird()
print(w == None)   # True，因为它自己的 __eq__ 永远返回 True
print(w is None)   # False，不走 __eq__
```

所以规范写法永远是 `if x is None` / `if x is not None`。

## 六、`is` 在 CPython 底层是怎么实现的

### 6.1 PyObject 结构体

CPython 里每个 Python 对象都是一个 `PyObject` 结构体的指针，变量存的就是这个指针值。`PyObject` 是所有 Python 对象的通用头，至少包含两个字段：

1. **引用计数**（`ob_refcnt`）：用于内存管理，记录有多少个变量指向该对象，计数归零时 CPython 会自动回收其内存。
2. **类型指针**（`ob_type`）：指向一个类型对象，这个类型对象定义了该对象是什么、支持哪些操作。

### 6.2 ceval.c 主循环

`ceval.c` 是 CPython 的核心求值循环文件，负责执行 Python 字节码。Python 源码被编译为字节码后，会进入 `ceval.c` 里的求值函数（老版本叫 `PyEval_EvalFrameEx`，较新的版本里叫 `_PyEval_EvalFrameDefault`）：

1. **取指令**：从当前执行帧的字节码指令流中，读取下一条指令。
2. **分发执行**：通过一个大的 switch-case 语句，跳转到对应指令的处理代码。
3. **操作对象**：这些指令本质上都在操作"操作数栈"，栈里放的是 `PyObject *` 指针；处理完把结果打包成一个新的 `PyObject *` 压回栈中。
4. **循环**：回到循环开头取下一条指令，直到当前帧的所有字节码执行完毕。

### 6.3 `is` 对应的字节码

`is` 操作对应的字节码是 `IS_OP`（Python 3.9 引入，`IS_OP 0` 表示 `is`，`IS_OP 1` 表示 `is not`；3.8 及以前是 `COMPARE_OP` 带一个 `is` 参数）。在 `ceval.c` 的主循环里，它就是一次指针比较——比较两个 `PyObject *` 的地址是否相同，完全不碰 `__eq__`。

```python
import dis

def f(a, b):
    return a is b

dis.dis(f)
```

```text
  4           LOAD_FAST_LOAD_FAST      1 (a, b)
              IS_OP                    0
              RETURN_VALUE
```

---

## 速查

| 场景 | 用什么 |
| --- | --- |
| 判断是不是同一个对象、单例（`None`、`True`、`False`） | `is` / `is not` |
| 判断值是否相等 | `==` |
| 自定义类要支持 `==` | 重写 `__eq__`，并记得同步重写 `__hash__` |
| 缓存 / 驻留现象 | 只能当实现细节看，不能当语言保证用 |
