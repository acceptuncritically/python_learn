# Python yield 与生成器

`yield` 是生成器的关键字，用法上和 `return` 很像，但行为完全不同：`return` 直接把函数结束掉，`yield` 只是把值交出去，函数体在这里挂起，下次被唤醒时从挂起的位置继续往下执行。正因为这个特性，生成器可以逐个产出数据，逐步迭代处理大数据或流数据，而不用一次性把全部结果装进内存。

```python
def simple_generator():
    yield 1
    yield 2
    yield 3

gen = simple_generator()
for index, value in enumerate(gen):
    print(f"第 {index} 个值是: {value}")
# 第 0 个值是: 1
# 第 1 个值是: 2
# 第 2 个值是: 3
```

`enumerate` 的下标从 0 开始，所以打印出来是“第 0 个值”。

## 1. 生成器是“惰性求值”，只能被遍历一次

生成器不会在创建时就算出所有结果，用到哪个才产出哪个。也正因为它是“边走边产”的，走过的位置不会回头，所以**生成器只能遍历一次**，遍历完就空了，无法再次遍历。

```python
gen = simple_generator()
print(list(gen))  # 输出 [1, 2, 3]
print(list(gen))  # 输出 [] （已经空了）
```

需要重复使用就重新调用一次 `simple_generator()` 造一个新的生成器，而不是复用同一个对象。

## 2. next() 的越界问题

每次调用 `next()`，生成器就在 `yield` 处停下并返回一个值；再次调用 `next()`，会从上一个停下的位置继续执行。

```python
gen = simple_generator()
print(next(gen))  # 输出: 1
print(next(gen))  # 输出: 2
print(next(gen))  # 输出: 3
print(next(gen))  # 抛 StopIteration
```

值取完之后再调 `next()` 就会抛 `StopIteration`，这就是“越界”。`for` 循环内部其实就是不断调用 `next()`，并自动捕获 `StopIteration` 来正常结束循环，所以 `for` 遍历完不报错，手写 `next()` 取过头就会报错。

上一节的 `for` 循环跑完后，那个 `gen` 已经被耗尽，此时再 `next(gen)` 同样会抛 `StopIteration`。想继续演示 `next()`，必须重新创建：

```python
gen = simple_generator()  # 重新创建，不复用已经被 for 耗尽的那个
print(next(gen))  # 输出: 1
```

## 3. 生成器表达式

和列表推导式写法相似，区别是**用圆括号**，返回的是生成器对象而不是列表。它不是一次性生成所有元素，而是按需生成。

```python
gen_exp = (x * x for x in range(5))
print(next(gen_exp))  # 输出: 0
print(next(gen_exp))  # 输出: 1
```

用 `sum()`、`max()`、`any()` 这类接受可迭代对象的函数去消费它时，也不需要额外加括号。

## 4. 双向通信：send()

生成器不仅能向调用者返回值，还能从调用者接收值，这通过 `send()` 方法实现，可以在执行过程中动态地把值传递回生成器。

```python
def double_yield():
    x = yield
    while True:
        x = yield x * 2

gen = double_yield()
next(gen)            # 启动生成器，输出 None
print(gen.send(10))  # 输出: 20
print(gen.send(5))   # 输出: 10
```

1. `x = yield` 是一条双向通道：执行到 `yield` 时生成器挂起，并把 `yield` 后面的值（没有值就是 `None`）返回给调用方。
2. 当调用 `send(10)` 时，生成器恢复执行，`10` 就作为整个 `yield` 表达式的返回值赋给 `x`。

## 5. 冷启动机制

Python 的生成器有一个冷启动机制：当调用 `gen = double_yield()` 时，函数体内的代码一行都不会执行，仅仅创建了一个生成器对象。需要先用 `next(gen)` 开机——推进到第一个 `yield` 处，接收 `x`，然后一直停留在 `while` 循环里运行。

这也是为什么 `send()` 第一次不能直接传非 `None` 的值：生成器还没跑到 `yield`，没有地方接住这个值。规范的做法是先 `next(gen)`（等价于 `gen.send(None)`）启动，之后再用 `send()` 传值。

## 6. 其他方法：throw() 与 close()

`throw(exception_type, value=None, traceback=None)`：向生成器引发一个异常，生成器内部可以捕获这个异常进行处理。

`close()`：关闭生成器，并向生成器抛出一个 `GeneratorExit` 异常，从而终止迭代。

```python
def exception_handling_generator():
    try:
        while True:
            yield
    except GeneratorExit:
        print("Generator closed")

gen = exception_handling_generator()
next(gen)
gen.close()  # 输出: Generator closed
```

---

## 附：本次整理修正的几处

1. `for` 循环之后紧接 `print(next(gen))` 是跑不通的——此时生成器已耗尽，会抛 `StopIteration`，不会输出 1、2、3。已改为重新创建生成器后再演示 `next()`。
2. “next() 的越界问题”这一节补上了越界时抛的正是 `StopIteration`，以及 `for` 循环为何不受影响。
3. 补全了代码缩进，修正了“并后一直在 while 里运行”的语病，`or None` 改为中文表述。
