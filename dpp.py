"""
Dining Philosophers Problem (with ASCII Gantt Timeline)
Author: Tavishi Amla
Minor Project | Skill Incubation Innovation Entrepreneurship Development Centre, University of Jammu
B. Tech (AI & MI) Semester 5th

-----------------------------------------------
Modes:
  1. Unsynchronized  – prone to deadlock.
  2. Synchronized    – deadlock-free using 'waiter' semaphore.
Features:
  • Terminal-based simulation
  • Live metrics: total meals, fairness, time-to-deadlock
  • ASCII Gantt timeline visualization
-----------------------------------------------
"""

import threading
import time
import random
import statistics
import shutil

# -------- CONFIGURATION --------
NUM_PHILOSOPHERS = 5
RUN_TIME = 25
THINK_TIME = (0.5, 1.2)
EAT_TIME = (0.6, 1.5)
MODE = "sync"        # choose "sync" or "unsync"
PRINT_INTERVAL = 2.0

# -------- GLOBALS --------
forks = [threading.Semaphore(1) for _ in range(NUM_PHILOSOPHERS)]
waiter = threading.Semaphore(NUM_PHILOSOPHERS - 1)
stop_simulation = False
meals_eaten = [0] * NUM_PHILOSOPHERS
timeline = [[] for _ in range(NUM_PHILOSOPHERS)]
lock = threading.Lock()
last_meal_time = time.time()

# terminal width for Gantt
TERM_WIDTH = shutil.get_terminal_size().columns - 15


def philosopher(i):
    """Main philosopher thread loop."""
    global last_meal_time

    left = i
    right = (i + 1) % NUM_PHILOSOPHERS

    while not stop_simulation:
        # Thinking
        time.sleep(random.uniform(*THINK_TIME))

        if MODE == "sync":
            waiter.acquire()
            forks[left].acquire()
            forks[right].acquire()

            eat(i)

            forks[left].release()
            forks[right].release()
            waiter.release()

        else:
            forks[left].acquire()
            time.sleep(random.uniform(0.1, 0.3))
            forks[right].acquire()

            eat(i)

            forks[left].release()
            forks[right].release()

        with lock:
            last_meal_time = time.time()


def eat(i):
    """Philosopher eats and logs to timeline."""
    dur = random.uniform(*EAT_TIME)
    with lock:
        meals_eaten[i] += 1
        timeline[i].append(("█", dur))  # eating block
        print(f"Philosopher {i+1} is eating (Meal {meals_eaten[i]})")
    time.sleep(dur)


def monitor():
    """Print metrics and ASCII Gantt timeline."""
    global stop_simulation
    start = time.time()
    last_print = 0
    deadlock_limit = 6

    while not stop_simulation:
        now = time.time()
        elapsed = now - start

        # Deadlock detection for unsync mode
        if MODE == "unsync" and (now - last_meal_time > deadlock_limit):
            print("\n💀 DEADLOCK DETECTED!")
            print(f"⏱ Time-to-deadlock: {elapsed:.2f}s\n")
            stop_simulation = True
            break

        if now - last_print >= PRINT_INTERVAL:
            render_metrics(elapsed)
            render_gantt()
            last_print = now

        if elapsed >= RUN_TIME:
            stop_simulation = True
            break

        time.sleep(0.3)

    render_metrics(time.time() - start, final=True)
    render_gantt(final=True)
    print("\n✅ Simulation complete.\n")


def render_metrics(elapsed, final=False):
    """Display key metrics and stats."""
    with lock:
        total = sum(meals_eaten)
        fairness = statistics.pstdev(meals_eaten)
        print(f"\n⏱ {elapsed:5.1f}s | 🍽 Meals: {total:3d} | ⚖ Fairness σ: {fairness:0.2f} | Mode: {MODE.upper()}")
        print("   Meals per philosopher:", meals_eaten)
        if final:
            print("-" * 60)


def render_gantt(final=False):
    """Draw ASCII timeline for each philosopher."""
    print("\n--- GANTT TIMELINE ---")
    with lock:
        max_len = max(len(t) for t in timeline) or 1
        for i in range(NUM_PHILOSOPHERS):
            row = "".join(symbol for symbol, _ in timeline[i])
            row = (row + " " * TERM_WIDTH)[:TERM_WIDTH]
            print(f"P{i+1}: {row}")
        if final:
            print("-" * 60)


def main():
    """Run the simulation."""
    global stop_simulation
    stop_simulation = False

    print("-----------------------------------------------")
    print(f"Dining Philosophers Simulation ({MODE.upper()} MODE)")
    print(f"Philosophers: {NUM_PHILOSOPHERS} | Run time: {RUN_TIME}s")
    print("-----------------------------------------------")

    threads = [threading.Thread(target=philosopher, args=(i,)) for i in range(NUM_PHILOSOPHERS)]
    mon = threading.Thread(target=monitor)

    for t in threads:
        t.start()
    mon.start()

    for t in threads:
        t.join()
    mon.join()


if __name__ == "__main__":
    main()
