# enumerate() 的用法

`enumerate()` 是 Python 中的一个内置函数，它用于将一个可迭代对象组合为一个索引序列，同时返回数据和数据下标。

## 1. 基本用法

```python
items = ['a', 'b', 'c']
for index, value in enumerate(items):
    print(index, value)
```

也可指定起始索引：

```python
for index, value in enumerate(items, start=1):
    print(index, value)
```

## 2. 与字典一起使用

直接 `enumerate(字典)` 遍历到的是**键**，拿不到值。要同时拿到索引、键和值，需要把 `.items()` 交给 `enumerate()`：

```python
dict_items = {'a': 1, 'b': 2, 'c': 3}
for index, (key, value) in enumerate(dict_items.items()):
    print(index, key, value)
```

## 3. 与文件一起使用，用来跟踪当前的行号

```python
with open('file.txt', 'r') as file:
    for line_number, line in enumerate(file, start=1):
        print(line_number, line)
```

## 4. 与 zip() 结合使用，来同时遍历多个序列

`zip()` 返回的是一个迭代器，像拉链一样生成一个个元组，所以只能被遍历一次。

### （1）长度以最短的为准

```python
list1 = [1, 2, 3, 4]
list2 = ['A', 'B']
print(list(zip(list1, list2)))
# 输出: [(1, 'A'), (2, 'B')]
# 注意：3 和 4 被丢弃了，因为 list2 不够长。
```

### （2）支持多参数

```python
print(list(zip([1, 2], ['a', 'b'], [True, False])))
# 输出: [(1, 'a', True), (2, 'b', False)]
```

```python
items1 = [1, 2, 3]
items2 = ['a', 'b', 'c']
for index, (item1, item2) in enumerate(zip(items1, items2)):
    print(index, item1, item2)
```
