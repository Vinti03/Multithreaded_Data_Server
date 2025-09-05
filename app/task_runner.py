"""Implementation of a thread pool using the concurrent.futures module."""
import os
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


class ThreadPool:
    """Implementation of a thread pool using the concurrent.futures module."""

    __instance = None

    def __new__(cls):
        """Create a singleton instance of the thread pool."""
        if not cls.__instance:
            cls.__instance = super(ThreadPool, cls).__new__(cls)
        return cls.__instance

    def __init__(self):
        """Initialize the thread pool with default settings."""
        self.thread_count = self._determine_thread_count()
        self.task_count = 1
        self.active = threading.Event()
        self.active.set()
        self.executor = None
        self.jobs = {}      # Mapping: "job_id_<n>" -> status string
        self.futures = {}   # Mapping: job id number -> Future
        self.logger = None

    def _determine_thread_count(self):
        """Determine the number of threads to use based on environment or CPU count."""
        thread_env = os.environ.get("TP_NUM_OF_THREADS")
        return int(thread_env) if thread_env is not None else (os.cpu_count() or 2)

    def set_logger(self, logger):
        """Set the logger instance for the thread pool."""
        self.logger = logger

    def start(self):
        """Start the thread pool with the configured number of workers."""
        self.executor = ThreadPoolExecutor(max_workers=self.thread_count)

    def submit(self, fn, *args, **kwargs):
        """Submit a task to the thread pool for execution."""
        if not self.active.is_set():
            return None

        job_id = self.task_count
        self.task_count += 1
        key = f"job_id_{job_id}"
        self.jobs[key] = "running"

        # Define a function to execute the task instead of using lambda
        def task():
            return self._execute_task(fn, args, kwargs, job_id)

        future = self.executor.submit(task)
        self.futures[job_id] = future

        return job_id

    def _execute_task(self, fn, args, kwargs, job_id):
        """Execute the given function, update status and save the result."""
        try:
            result = fn(*args, **kwargs)
            self._save_result(job_id, result)
            self.jobs[f"job_id_{job_id}"] = "done"
            return result
        except Exception as error:
            self.jobs[f"job_id_{job_id}"] = "error"
            if self.logger:
                self.logger.error("Error in job %s: %s", job_id, error)
            raise

    def shutdown(self):
        """Shutdown the thread pool gracefully."""
        self.active.clear()
        if self.executor:
            self.executor.shutdown(wait=False)

    def _save_result(self, job_id, result):
        """Save the result of a task to a file."""
        try:
            base_path = os.getcwd()
            results_folder = os.path.join(base_path, "results")
            if not os.path.exists(results_folder):
                os.makedirs(results_folder)

            output_path = os.path.join(results_folder, f"out-{job_id}.json")

            with open(output_path, mode="w", encoding="utf-8") as file:
                data_to_save = result if isinstance(result, dict) else result.to_dict()
                json.dump(data_to_save, file)
        except (IOError, TypeError, ValueError) as e:
            if self.logger:
                self.logger.error("Failed to save result for job %s: %s", job_id, e)

    def save_result(self, job_id, result):
        """Public API for saving a result (delegates to _save_result)."""
        self._save_result(job_id, result)

    def get_result(self, job_id):
        """Return the result of a task from its output file."""
        try:
            # Job ID is expected to be of the form "job_id_x"
            job_parts = job_id.rpartition("_")
            task_id = job_parts[2]

            results_path = Path.cwd() / "results" / f"out-{task_id}.json"
            with results_path.open("r", encoding="utf-8") as file:
                return file.read()
        except (IOError, ValueError) as e:
            if self.logger:
                self.logger.error("Error retrieving result for job %s: %s", job_id, e)
            return None