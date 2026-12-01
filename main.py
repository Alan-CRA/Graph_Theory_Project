import os

def choose_table():
    folder = "Test files-20261124"

    while True:
        choice = input("\nEnter table number (1-14) or q to quit: ").strip()

        if choice.lower() in ["q", "quit", "exit"]:
            return None

        if choice.isdigit() and 1 <= int(choice) <= 14:
            filename = os.path.join(folder, f"table {int(choice)}.txt")
            if os.path.isfile(filename):
                return filename
            print("Table file not found:", filename)
        else:
            print("Invalid input. Enter a number between 1 and 14.")

def build_graph(filename):
    tasks = []

    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                numbers = list(map(int, line.split()))
                tasks.append((numbers[1], numbers[2:]))  # (duration, predecessors)

    n = len(tasks)
    omega = n + 1
    size = n + 2

    # Display constraint table
    print("\n========== STEP 1: CONSTRAINT TABLE ==========")
    print(f"{'Task':<10}{'Duration':<12}Predecessors")
    for i, (duration, preds) in enumerate(tasks, start=1):
        print(f"{i:<10}{duration:<12}{preds if preds else 'None'}")

    # Build value matrix (None = no edge)

    graph = []
    for i in range(size):
        row = []
        for j in range(size):
            row.append(None)
        graph.append(row)
    
    has_successor = []
    for i in range(n + 1):
        has_successor.append(False)
    
    edges = []

    for i, (duration, preds) in enumerate(tasks, start=1):
        if not preds:
            graph[0][i] = 0
            edges.append((0, i, 0))
        else:
            for p in preds:
                weight = tasks[p - 1][0]
                graph[p][i] = weight
                has_successor[p] = True
                edges.append((p, i, weight))

    # Connect final tasks to omega
    for task in range(1, n + 1):
        if not has_successor[task]:
            weight = tasks[task - 1][0]
            graph[task][omega] = weight
            edges.append((task, omega, weight))

    print("\n========== BUILDING THE SCHEDULING GRAPH ==========")
    print("Number of vertices:", size)
    print("Number of edges:", len(edges))
    for u, v, w in sorted(edges):
        print(f"{u} -> {v} = {w}")

    return graph

def display_matrix(graph):
    print("\n========== STEP 2: VALUE MATRIX ==========")
    n = len(graph)

    # Display column headings
    print("     ", end="")
    for j in range(n):
        print(f"{j:>5}", end="")
    print()
    print("-" * (5 * n + 5))

    # Display matrix rows
    for i in range(n):
        print(f"{i:>3} |", end="")
        for j in range(n):
            if graph[i][j] is None:
                print(f"{'*':>5}", end="")
            else:
                print(f"{graph[i][j]:>5}", end="")
        print()

def check_graph(graph):
    print("\n========== STEP 3: GRAPH VALIDATION ==========")
    n = len(graph)
    valid = True

    incoming = []
    outgoing = []
    for i in range(n):
        incoming.append(0)
        outgoing.append(0)

    for i in range(n):
        for j in range(n):
            if graph[i][j] is not None:
                outgoing[i] += 1
                incoming[j] += 1

    # 1. Single entry point
    entries = []
    for i in range(n):
        if incoming[i] == 0:
            entries.append(i)

    if entries == [0]:
        print("There is one entry point: 0")
    else:
        print("ERROR: Entry points:", entries)
        valid = False

    # 2. Single exit point
    exits = []
    for i in range(n):
        if outgoing[i] == 0:
            exits.append(i)

    if exits == [n - 1]:
        print("There is one exit point:", n - 1)
    else:
        print("ERROR: Exit points:", exits)
        valid = False

    # 3. Cycle detection & ranks (elimination of entry points)
    print("\nDetecting cycles using elimination of entry points...")
    remaining = set(range(n))
    degree = incoming.copy()
    ranks = {}
    rank = 0

    while remaining:
        entry_points = []
        for v in sorted(remaining):
            if degree[v] == 0:
                entry_points.append(v)

        if len(entry_points) == 0:
            print("Entry points: None")
            print("Remaining vertices:", sorted(remaining))
            print("A cycle has been detected.")
            valid = False
            break

        print("Entry points:", entry_points)
        for u in entry_points:
            ranks[u] = rank
            remaining.remove(u)
            for v in range(n):
                if graph[u][v] is not None:
                    degree[v] -= 1

        if remaining:
            print("Remaining vertices:", sorted(remaining))
        else:
            print("Remaining vertices: None")

        rank += 1

    if len(remaining) == 0:
        print("There is no cycle.")

    # 4. Same outgoing weights per vertex
    same_weights = True
    for u in range(n):
        weights = []
        for v in range(n):
            if graph[u][v] is not None:
                weights.append(graph[u][v])

        if len(set(weights)) > 1:
            print(f"ERROR: Vertex {u} has different outgoing weights: {weights}")
            same_weights = False

    if same_weights:
        print("All outgoing edges of each vertex have the same weight.")
    else:
        valid = False

    # 5. Outgoing edges of vertex 0 have weight 0
    zero_entry = True
    for v in range(n):
        if graph[0][v] is not None:
            if graph[0][v] != 0:
                zero_entry = False

    if zero_entry:
        print("All outgoing edges of vertex 0 have weight 0.")
    else:
        print("ERROR: Outgoing edges of vertex 0 are not all zero.")
        valid = False

    # 6. No negative edges
    has_negative = False
    for i in range(n):
        for j in range(n):
            if graph[i][j] is not None:
                if graph[i][j] < 0:
                    has_negative = True

    if not has_negative:
        print("There are no negative-weight edges.")
    else:
        print("ERROR: Negative-weight edges detected.")
        valid = False

    if valid:
        print("\nThis is a valid scheduling graph.")
    else:
        print("\nThis is NOT a valid scheduling graph.")

    return valid, ranks


def calculate_calendars(graph, ranks):
    n = len(graph)
    omega = n - 1
    order = sorted(ranks, key=lambda v: (ranks[v], v))

    # Step 4: Ranks
    print("\n========== STEP 4: VERTEX RANKS ==========")
    print(f"{'Vertex':<12}{'Rank':<10}")
    print("-" * 22)
    for v in order:
        print(f"{v:<12}{ranks[v]:<10}")

    # Step 5: Earliest dates
    print("\n========== STEP 5: EARLIEST DATES ==========")
    earliest = []
    for i in range(n):
        earliest.append(0)

    for u in order:
        for v in range(n):
            if graph[u][v] is not None:
                new_date = earliest[u] + graph[u][v]
                if new_date > earliest[v]:
                    earliest[v] = new_date
                    print(f"Updating vertex {v}: {earliest[v]}")
    print("Earliest dates:", earliest)

    # Latest dates
    print("\n========== LATEST DATES ==========")
    latest = []
    for i in range(n):
        latest.append(earliest[omega])

    for u in reversed(order):
        for v in range(n):
            if graph[u][v] is not None:
                new_date = latest[v] - graph[u][v]
                if new_date < latest[u]:
                    latest[u] = new_date
                    print(f"Updating vertex {u}: {latest[u]}")
    print("Latest dates:", latest)

    # Total float
    total_float = []
    for i in range(n):
        total_float.append(latest[i] - earliest[i])

    # Free float
    free_float = []
    for i in range(n):
        free_float.append(0)

    for u in range(n):
        values = []
        for v in range(n):
            if graph[u][v] is not None:
                value = earliest[v] - earliest[u] - graph[u][v]
                values.append(value)
        if len(values) > 0:
            free_float[u] = min(values)

    print("\n========== CALENDAR RESULTS ==========")
    print(f"{'Vertex':<10}{'Rank':<10}{'Earliest':<12}{'Latest':<12}{'Total Float':<14}{'Free Float':<12}")
    print("-" * 70)
    for v in order:
        print(f"{v:<10}{ranks[v]:<10}{earliest[v]:<12}{latest[v]:<12}{total_float[v]:<14}{free_float[v]:<12}")

    return earliest, total_float


def find_critical_paths(graph, earliest, total_float):
    print("\n========== STEP 6: CRITICAL PATHS ==========")
    n = len(graph)
    omega = n - 1
    paths = []

    def dfs(u, path):
        if u == omega:
            paths.append(path.copy())
            return

        for v in range(n):
            w = graph[u][v]
            if w is not None:
                if total_float[u] == 0 and total_float[v] == 0 and earliest[u] + w == earliest[v]:
                    path.append(v)
                    dfs(v, path)
                    path.pop()

    dfs(0, [0])

    print("Minimum project duration:", earliest[omega])
    if len(paths) == 0:
        print("No critical path found.")
    else:
        for i, path in enumerate(paths, start=1):
            print(f"Critical Path {i}: {' -> '.join(map(str, path))}")


print("======================================")
print("         PROJECT SCHEDULING")
print("======================================")

while True:
    filename = choose_table()
    if filename is None:
        print("Exiting program.")
        break

    graph = build_graph(filename)
    display_matrix(graph)
    valid, ranks = check_graph(graph)

    if valid:
        earliest, total_float = calculate_calendars(graph, ranks)
        find_critical_paths(graph, earliest, total_float)

    answer = input("\nDo you want to test another table? (y/n): ").strip().lower()
    if answer not in ["y", "yes"]:
        print("Exiting program.")
        break