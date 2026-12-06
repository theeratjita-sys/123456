best = 350
coin = 5
gub_lv = 2
speed_lv = 1 
hp_lv = 3

line = (
    str(best)
    +","
    +str(coin)
    +","
    +str(gub_lv)
    +","
    +str(speed_lv)
    +","
    +str(hp_lv)  
)
print(line)

data = line.split(",")
print(data)

my_coin = data[1]
print(int(my_coin)+1)