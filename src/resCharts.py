import matplotlib.pyplot as plt
import sys

p1Win = []
p2Win = []
draw = []
with open(f"results/h{sys.argv[1]}_h{sys.argv[2]}.txt", "r", encoding="utf-8") as file:
    for line in file:
        l = line.split()
        if len(l) == 0:
            continue
        if l[0] == "Draws:":
            draw.append(int(l[1]))
        elif l[0] == "Player":
            if l[1] == "1:":
                p1Win.append(int(l[2]))
            else:
                p2Win.append(int(l[2]))
depth = [i for i in range(3,3+len(draw))]

fig, ax = plt.subplots()
ax.stackplot(
    depth,
    p1Win,
    draw,
    p2Win,
    labels=[f'h{sys.argv[1]} (X)', 'Draw', f'h{sys.argv[2]} (O)'],
    colors=['#1f77b4', "#6b6b6b", '#2ca02c'],
    alpha=0.8,
)

ax.legend(loc='best')
ax.set_title(f'Win Rates for h{sys.argv[1]} vs h{sys.argv[2]}')
ax.set_xlabel('Depth')
ax.set_ylabel('Win Percentage')

plt.savefig(f"results/graphs/h{sys.argv[1]}vh{sys.argv[2]}.png")