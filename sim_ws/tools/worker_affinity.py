"""Keep the serial RK4 worker on fast cores on heterogeneous Linux CPUs.

Respect an existing affinity restriction. Uniform CPUs retain the OS policy;
V14_WORKER_CPUSET=all disables this preference, or supply an explicit CPU list.
This changes scheduling only, never thread counts or numerical operations.
"""
import os
from pathlib import Path
import shutil


def performance_cpus(allowed=None, frequencies=None, policy=None):
    if allowed is None:
        if not hasattr(os, 'sched_getaffinity'):
            return []
        allowed = sorted(os.sched_getaffinity(0))
    policy = os.environ.get('V14_WORKER_CPUSET', 'auto') if policy is None else policy
    if policy == 'all':
        return []
    if policy != 'auto':
        requested = set()
        for part in policy.split(','):
            ends = [int(v) for v in part.split('-')]
            if len(ends) > 2:
                raise ValueError('Invalid worker CPU list')
            requested.update(range(ends[0], ends[-1] + 1))
        if not requested or not requested.issubset(set(allowed)):
            raise ValueError('Worker CPU list must lie within the allowed CPU set')
        return sorted(requested)
    if frequencies is None:
        frequencies = {}
        for cpu in allowed:
            try:
                frequencies[cpu] = int(Path(f'/sys/devices/system/cpu/cpu{cpu}/cpufreq/cpuinfo_max_freq').read_text())
            except (OSError, ValueError):
                return []
    if not frequencies or min(frequencies.values()) >= .9 * max(frequencies.values()):
        return []
    return [cpu for cpu in allowed if frequencies[cpu] >= .9 * max(frequencies.values())]


def worker_command(command, cpus):
    return ['taskset', '--cpu-list', ','.join(map(str, cpus)), *command] if cpus and shutil.which('taskset') else command
