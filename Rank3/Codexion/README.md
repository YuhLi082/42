*This project has been created as part of the 42 curriculum by yuhli*

# Codexion

## Description

Codexion is a C concurrency simulation inspired by the dining philosophers problem. Coder threads repeatedly compile, debug, and refactor while sharing a
circular set of USB dongles. Compiling requires two neighboring dongles, each released dongle has a cooldown, and a monitor thread stops the simulation when a coder burns out or when every coder reaches the required number of compiles.

## Instructions

Compile:

```sh
make
```

Run:

```sh
./codexion number_of_coders time_to_burnout time_to_compile time_to_debug time_to_refactor number_of_compiles_required dongle_cooldown scheduler
```

`scheduler` must be `fifo` or `edf`. Invalid arguments are rejected.

Example:

```sh
./codexion 2 5000 100 100 100 3 500 fifo
./codexion 2 5000 100 100 100 3 500 edf
./codexion 4 800 200 200 100 3 10 fifo
./codexion 4 900 200 200 100 3 10 fifo
```
To avoid burnout, time_to_burnout must be greater than
(N-1) * time_to_compile + time_to_debug + time_to_refactor
because a coder has to wait for all other N-1 coders to finish compiling before it can get the dongles again.

Clean:

```sh
make fclean
```

Leaks:

```sh
valgrind --leak-check=full --show-leak-kinds=all ./codexion 4 5000 200 200 100 3 10 fifo
```

## Blocking cases handled

A coder never holds only one dongle: requests are inserted into both neighboring dongles' queues, and the scheduler grants the pair only when both dongles are free and the request is at the head of both queues, preventing circular-wait deadlock.

Starvation is avoided with per-dongle priority queues: `fifo` serves requests by arrival order, `edf` serves the earliest burnout deadline first.

Dongle cooldown is enforced after every release. Since cooldown expiry is just a passage of time, waiting coders use `pthread_cond_timedwait` and re-run the scheduler on every wake-up instead of relying solely on a broadcast.

With one coder, left and right dongle indices are the same dongle, so a compile can never legally happen; this is detected explicitly so the coder waits until burnout instead of falsely "succeeding."

A monitor thread polls every coder's deadline and stops the simulation within a few milliseconds of an actual burnout. A dedicated log mutex prevents two state messages from interleaving on one line.

## Thread synchronization mechanisms

One thread per coder plus one monitor thread are created with `pthread_create` and joined in `main`. A central `pthread_mutex_t` protects all shared state: dongle ownership and cooldowns, each dongle's waiting heap, and every coder's request and deadline.

A condition variable coordinates waiting coders, who call
`pthread_cond_timedwait` in a loop and re-check both the grant flag and dongle cooldowns on each wake-up. Granting a request, releasing a dongle, or stopping
the simulation all call `pthread_cond_broadcast` so every relevant waiter is re-evaluated.

Each dongle owns a custom binary heap of pending requests, only ever pushed or popped while holding the central mutex, so two coders can never claim the same
dongle. A separate `log_mutex` serializes all `printf` calls used by both coder and monitor threads.

## Resources

- `man pthread_create`, `man pthread_cond_timedwait`, `man gettimeofday`
- The dining philosophers problem and Coffman's deadlock conditions
- Binary heap priority queue

AI was used as a tutor to explain threading concepts, review code
written by hand, and help debug two issues found via manual testing and
Valgrind: a cooldown-related deadlock from using `pthread_cond_wait` instead of `pthread_cond_timedwait`, and uninitialized struct fields after `malloc`. AI also helped structure this README.