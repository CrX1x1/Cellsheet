import ti_graphics

for i in range(5):
    ti_graphics.setFont(i)
    print(i, ti_graphics.string_size("j"))