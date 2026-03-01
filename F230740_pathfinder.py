import pygame, random, time, heapq
pygame.init()

# ---------------------- Configurations ----------------------
WIDTH = 600
ROWS = 25
win = pygame.display.set_mode((WIDTH, WIDTH))
pygame.display.set_caption("Dynamic Pathfinding Agent")

WHITE, BLACK, RED, GREEN, BLUE, YELLOW = (255,255,255),(0,0,0),(255,0,0),(0,255,0),(0,0,255),(255,255,0)
PATH_COLOR, GREY = (0,200,0),(200,200,200)

DYNAMIC_MODE = False
ALGO = "A*"
MODE = None
font = pygame.font.SysFont("arial", 18)

# ---------------------- Node Class ----------------------
class Node:
    def __init__(self, r, c, width, total):
        self.r, self.c = r, c
        self.x, self.y = c*width, r*width
        self.color, self.label = WHITE, ""
        self.width, self.total = width, total
        self.neighbors = []

    def get_pos(self):
        return self.r, self.c

    def is_barrier(self):
        return self.color == BLACK

    def reset(self):
        self.color, self.label = WHITE, ""

    def make_start(self):
        self.color, self.label = GREEN, "S"

    def make_goal(self):
        self.color, self.label = RED, "G"

    def make_barrier(self):
        self.color, self.label = BLACK, ""

    def make_open(self):
        self.color = YELLOW

    def make_closed(self):
        self.color = BLUE

    def make_path(self):
        self.color = PATH_COLOR

    def draw(self, win):
        pygame.draw.rect(win, self.color, (self.x, self.y, self.width, self.width))
        if self.label:
            text = font.render(self.label, True, BLACK)
            win.blit(text, (self.x+self.width//3, self.y+self.width//4))

    def update_neighbors(self, grid):
        self.neighbors = []
        directions = [(1,0),(-1,0),(0,1),(0,-1)]
        for dr, dc in directions:
            nr, nc = self.r+dr, self.c+dc
            if 0 <= nr < self.total and 0 <= nc < self.total:
                if not grid[nr][nc].is_barrier():
                    self.neighbors.append(grid[nr][nc])

# ---------------------- Heuristic & Path ----------------------
def heuristic(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])

def build_path(came_from, current, draw):
    cost = 0
    while current in came_from:
        current = came_from[current]
        current.make_path()
        cost += 1
        draw()
    return cost

# ---------------------- Search Algorithm ----------------------
def search(draw, grid, start, goals):
    start_time = time.time()
    count = 0
    open_set = []
    heapq.heappush(open_set, (0, count, start))
    came_from = {}
    g_score = {n: float("inf") for row in grid for n in row}
    g_score[start] = 0
    f_score = {n: float("inf") for row in grid for n in row}
    f_score[start] = min(heuristic(start.get_pos(), g.get_pos()) for g in goals)
    open_set_hash = {start}
    visited_nodes = 0

    while open_set:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()

        current = heapq.heappop(open_set)[2]
        open_set_hash.remove(current)
        visited_nodes += 1

        if current in goals:
            path_len = build_path(came_from, current, draw)
            print(f"Visited Nodes: {visited_nodes} | Path Cost: {path_len} | Execution(ms): {round((time.time()-start_time)*1000,2)}")
            return True

        for neighbor in current.neighbors:
            temp_g = g_score[current]+1
            if temp_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = temp_g
                if ALGO == "A*":
                    f_score[neighbor] = temp_g + min(heuristic(neighbor.get_pos(), g.get_pos()) for g in goals)
                else:
                    f_score[neighbor] = min(heuristic(neighbor.get_pos(), g.get_pos()) for g in goals)
                if neighbor not in open_set_hash:
                    count += 1
                    heapq.heappush(open_set, (f_score[neighbor], count, neighbor))
                    open_set_hash.add(neighbor)
                    neighbor.make_open()

        draw()
        if current != start:
            current.make_closed()

        if DYNAMIC_MODE and random.random()<0.02:
            r, c = random.randint(0,ROWS-1), random.randint(0,ROWS-1)
            n = grid[r][c]
            if n != start and n not in goals:
                n.make_barrier()
                for row in grid:
                    for node in row:
                        node.update_neighbors(grid)

    return False

# ---------------------- Grid Functions ----------------------
def make_grid(rows, width):
    gap = width//rows
    return [[Node(r,c,gap,rows) for c in range(rows)] for r in range(rows)]

def draw_grid(win, rows, width):
    gap = width//rows
    for i in range(rows):
        pygame.draw.line(win, GREY, (0,i*gap),(width,i*gap))
        for j in range(rows):
            pygame.draw.line(win, GREY, (j*gap,0),(j*gap,width))

def draw(win, grid, rows, width):
    win.fill(WHITE)
    for row in grid:
        for node in row:
            node.draw(win)
    draw_grid(win, rows, width)
    pygame.display.update()

def get_clicked_pos(pos, rows, width):
    gap = width//rows
    x, y = pos
    return y//gap, x//gap

# ---------------------- Main Loop ----------------------
def main(win, width):
    global DYNAMIC_MODE, ALGO, MODE
    grid = make_grid(ROWS, width)
    start = None
    goals = []
    run = True

    while run:
        draw(win, grid, ROWS, width)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            if pygame.mouse.get_pressed()[0]:
                r, c = get_clicked_pos(pygame.mouse.get_pos(), ROWS, width)
                node = grid[r][c]
                if MODE=="START" and not start and node not in goals:
                    start = node; start.make_start(); MODE=None
                elif MODE=="GOAL" and node != start:
                    node.make_goal(); goals.append(node); MODE=None
                elif node != start and node not in goals:
                    node.make_barrier()

            elif pygame.mouse.get_pressed()[2]:
                r,c = get_clicked_pos(pygame.mouse.get_pos(), ROWS, width)
                node = grid[r][c]
                if node == start: start=None
                if node in goals: goals.remove(node)
                node.reset()

            if event.type == pygame.KEYDOWN:
                if event.key==pygame.K_s: MODE="START"
                if event.key==pygame.K_g: MODE="GOAL"
                if event.key==pygame.K_c: start=None; goals=[]; grid=make_grid(ROWS,width)
                if event.key==pygame.K_r:
                    for row in grid:
                        for n in row:
                            if random.random()<0.3: n.make_barrier()
                if event.key==pygame.K_1: ALGO="A*"; print("Algorithm: A*")
                if event.key==pygame.K_2: ALGO="GBFS"; print("Algorithm: Greedy Best First")
                if event.key==pygame.K_d: DYNAMIC_MODE=not DYNAMIC_MODE; print("Dynamic Mode:",DYNAMIC_MODE)
                if event.key==pygame.K_SPACE and start and goals:
                    for row in grid:
                        for n in row:
                            n.update_neighbors(grid)
                    search(lambda: draw(win, grid, ROWS, width), grid, start, goals)

    pygame.quit()

main(win, WIDTH)