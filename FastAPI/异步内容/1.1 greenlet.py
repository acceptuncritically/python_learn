from greenlet import greenlet
def test1():
    print(123)
    gr2.switch()
    print(456)
    gr2.switch()

def test2():
    print(789)
    gr1.switch()
    print('012')

gr1 = greenlet(test1)
gr2 = greenlet(test2)
gr1.switch()  #去执行test1的函数

# test1()->print(123)->test2()->print(789)->test1()->print(456)->test2()->print('012')
