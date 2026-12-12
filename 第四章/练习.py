with open("第四章/csv_data/m","w",encoding="utf-8") as f:
    for row in range(1,6):
        f.write(str(row))
        # write写入的数据必须是字符串
        #直接写到文本里