"""API routes for the nutritional and physical activity data service."""

import json
from flask import request, jsonify
from app import webserver as app


def make_response(payload, status=200):
    """Create a standardized JSON response with appropriate status code."""
    return jsonify(payload), status


@app.route("/api/post_endpoint", methods=["POST"])
def post_endpoint():
    """Test endpoint for receiving POST data."""
    payload = request.get_json()
    app.logger.info("Entering post_endpoint with payload: %s", payload)
    if payload is None:
        app.logger.warning("No JSON payload found in request")
        return make_response({"error": "No JSON payload found"}, 400)
    app.logger.info("POST received: %s", payload)
    response = make_response({"message": "Data received", "data": payload})
    app.logger.info("Exiting post_endpoint with status: %s", response[1])
    return response


@app.route("/api/get_results/<job_id>", methods=["GET"])
def get_results(job_id: str):
    """Retrieve the result of a given job."""
    app.logger.info("Entering get_results with job_id: %s", job_id)
    
    # Check if the job_id follows the expected format (job_id_X)
    if not job_id.startswith("job_id_"):
        app.logger.error("Invalid job id format: %s", job_id)
        return make_response({"status": "error", "reason": "Invalid job_id"}, 400)
    
    # Extract the numeric part
    try:
        jid = job_id[7:]  # remove the 'job_id_' prefix
        jid_int = int(jid)
    except (ValueError, TypeError):
        app.logger.error("Invalid job id: %s", job_id)
        return make_response({"status": "error", "reason": "Invalid job_id"}, 400)
    
    # Check if job_id exists in the jobs dictionary
    key = f"job_id_{jid_int}"
    if key not in app.tasks_runner.jobs:
        app.logger.error("Job id not found: %s", job_id)
        return make_response({"status": "error", "reason": "Invalid job_id"}, 404)
    
    # Get job status
    job_status = app.tasks_runner.jobs.get(key)
    
    # Handle running jobs
    if job_status == "running":
        app.logger.debug("Job %s is in progress", jid)
        return make_response({"status": "running"})
    
    # Handle completed jobs
    try:
        result_content = app.tasks_runner.get_result(key)
        parsed_result = json.loads(result_content)
        app.logger.debug("Job %s has finished", jid)
        return make_response({"status": "done", "data": parsed_result})
    except Exception as e:
        app.logger.error("Error retrieving result for job %s: %s", job_id, str(e))
        return make_response({"status": "error", "reason": "Failed to retrieve result"}, 500)


@app.route("/api/states_mean", methods=["POST"])
def states_mean_endpoint():
    """Return state mean values for the provided question."""
    params = request.get_json()
    app.logger.info("Entering states_mean_endpoint with params: %s", params)
    if not app.tasks_runner.active.is_set():
        response = make_response({"job_id": "job_id_-1", "reason": "shutting down"})
        app.logger.info("Exiting states_mean_endpoint - system shutting down")
        return response
    job_number = app.tasks_runner.submit(app.data_ingestor.states_mean, params)
    app.logger.info("Submitted states_mean task with id: %s", job_number)
    response = make_response({"job_id": f"job_id_{job_number}"})
    app.logger.info("Exiting states_mean_endpoint with job_id: job_id_%s", job_number)
    return response


@app.route("/api/state_mean", methods=["POST"])
def state_mean_endpoint():
    """Return the mean value for a specific state."""
    details = request.get_json()
    app.logger.info("Entering state_mean_endpoint with details: %s", details)
    if not app.tasks_runner.active.is_set():
        response = make_response({"job_id": "job_id_-1", "reason": "shutting down"})
        app.logger.info("Exiting state_mean_endpoint - system shutting down")
        return response
    job_number = app.tasks_runner.submit(app.data_ingestor.state_mean, details)
    app.logger.info("Submitted state_mean task with id: %s", job_number)
    response = make_response({"job_id": f"job_id_{job_number}"})
    app.logger.info("Exiting state_mean_endpoint with job_id: job_id_%s", job_number)
    return response


@app.route("/api/best5", methods=["POST"])
def best5_endpoint():
    """Return the best 5 states based on mean values."""
    req = request.get_json()
    app.logger.info("Entering best5_endpoint with request: %s", req)
    if not app.tasks_runner.active.is_set():
        response = make_response({"job_id": "job_id_-1", "reason": "shutting down"})
        app.logger.info("Exiting best5_endpoint - system shutting down")
        return response
    job_num = app.tasks_runner.submit(app.data_ingestor.best5, req)
    app.logger.info("Submitted best5 task with id: %s", job_num)
    response = make_response({"job_id": f"job_id_{job_num}"})
    app.logger.info("Exiting best5_endpoint with job_id: job_id_%s", job_num)
    return response


@app.route("/api/worst5", methods=["POST"])
def worst5_endpoint():
    """Return the worst 5 states based on mean values."""
    content = request.get_json()
    app.logger.info("Entering worst5_endpoint with content: %s", content)
    if not app.tasks_runner.active.is_set():
        response = make_response({"job_id": "job_id_-1", "reason": "shutting down"})
        app.logger.info("Exiting worst5_endpoint - system shutting down")
        return response
    job_num = app.tasks_runner.submit(app.data_ingestor.worst5, content)
    app.logger.info("Submitted worst5 task with id: %s", job_num)
    response = make_response({"job_id": f"job_id_{job_num}"})
    app.logger.info("Exiting worst5_endpoint with job_id: job_id_%s", job_num)
    return response


@app.route("/api/global_mean", methods=["POST"])
def global_mean_endpoint():
    """Return the global mean value for the specified question."""
    payload = request.get_json()
    app.logger.info("Entering global_mean_endpoint with payload: %s", payload)
    if not app.tasks_runner.active.is_set():
        response = make_response({"job_id": "job_id_-1", "reason": "shutting down"})
        app.logger.info("Exiting global_mean_endpoint - system shutting down")
        return response
    job_num = app.tasks_runner.submit(app.data_ingestor.global_mean, payload)
    app.logger.info("Submitted global_mean task with id: %s", job_num)
    response = make_response({"job_id": f"job_id_{job_num}"})
    app.logger.info("Exiting global_mean_endpoint with job_id: job_id_%s", job_num)
    return response


@app.route("/api/diff_from_mean", methods=["POST"])
def diff_from_mean_endpoint():
    """Return the difference between each state's mean and the global mean."""
    params = request.get_json()
    app.logger.info("Entering diff_from_mean_endpoint with params: %s", params)
    if not app.tasks_runner.active.is_set():
        response = make_response({"job_id": "job_id_-1", "reason": "shutting down"})
        app.logger.info("Exiting diff_from_mean_endpoint - system shutting down")
        return response
    job_num = app.tasks_runner.submit(app.data_ingestor.diff_from_mean, params)
    app.logger.info("Submitted diff_from_mean task with id: %s", job_num)
    response = make_response({"job_id": f"job_id_{job_num}"})
    app.logger.info("Exiting diff_from_mean_endpoint with job_id: job_id_%s", job_num)
    return response


@app.route("/api/state_diff_from_mean", methods=["POST"])
def state_diff_from_mean_endpoint():
    """Return the difference between a specific state's mean and the global mean."""
    info = request.get_json()
    app.logger.info("Entering state_diff_from_mean_endpoint with info: %s", info)
    if not app.tasks_runner.active.is_set():
        response = make_response({"job_id": "job_id_-1", "reason": "shutting down"})
        app.logger.info("Exiting state_diff_from_mean_endpoint - system shutting down")
        return response
    job_num = app.tasks_runner.submit(app.data_ingestor.state_diff_from_mean, info)
    app.logger.info("Submitted state_diff_from_mean task with id: %s", job_num)
    response = make_response({"job_id": f"job_id_{job_num}"})
    app.logger.info("Exiting state_diff_from_mean_endpoint with job_id: job_id_%s", job_num)
    return response


@app.route("/api/mean_by_category", methods=["POST"])
def mean_by_category_endpoint():
    """Return mean values by category grouped for the specified question."""
    payload = request.get_json()
    app.logger.info("Entering mean_by_category_endpoint with payload: %s", payload)
    if not app.tasks_runner.active.is_set():
        response = make_response({"job_id": "job_id_-1", "reason": "shutting down"})
        app.logger.info("Exiting mean_by_category_endpoint - system shutting down")
        return response
    job_num = app.tasks_runner.submit(app.data_ingestor.mean_by_category, payload)
    app.logger.info("Submitted mean_by_category task with id: %s", job_num)
    response = make_response({"job_id": f"job_id_{job_num}"})
    app.logger.info("Exiting mean_by_category_endpoint with job_id: job_id_%s", job_num)
    return response


@app.route("/api/state_mean_by_category", methods=["POST"])
def state_mean_by_category_endpoint():
    """Return category means for a specific state."""
    details = request.get_json()
    app.logger.info("Entering state_mean_by_category_endpoint with details: %s", details)
    if not app.tasks_runner.active.is_set():
        response = make_response({"job_id": "job_id_-1", "reason": "shutting down"})
        app.logger.info("Exiting state_mean_by_category_endpoint - system shutting down")
        return response
    job_num = app.tasks_runner.submit(
        app.data_ingestor.state_mean_by_category, details
    )
    app.logger.info("Submitted state_mean_by_category task with id: %s", job_num)
    response = make_response({"job_id": f"job_id_{job_num}"})
    app.logger.info("Exiting state_mean_by_category_endpoint with job_id: job_id_%s", job_num)
    return response


@app.route("/api/graceful_shutdown", methods=["POST"])
def graceful_shutdown():
    """Gracefully shutdown the task runner."""
    app.logger.info("Entering graceful_shutdown endpoint")
    app.logger.info("Received shutdown signal, stopping task runner")
    app.tasks_runner.shutdown()
    response = make_response({"status": "shutting down"})
    app.logger.info("Exiting graceful_shutdown endpoint")
    return response


@app.route("/api/jobs", methods=["GET"])
def jobs_status():
    """List all job statuses."""
    app.logger.info("Entering jobs_status endpoint")
    app.logger.info("Listing all job statuses")
    response = make_response({"status": "done", "data": app.tasks_runner.jobs})
    app.logger.info("Exiting jobs_status endpoint")
    return response


@app.route("/api/num_jobs", methods=["GET"])
def num_jobs():
    """Return count of running jobs."""
    app.logger.info("Entering num_jobs endpoint")
    app.logger.info("Counting running jobs")
    running = len([s for s in app.tasks_runner.jobs.values() if s == "running"])
    response = make_response({"job_count": running})
    app.logger.info("Exiting num_jobs endpoint with count: %s", running)
    return response


@app.route("/", methods=["GET"])
@app.route("/index", methods=["GET"])
def index():
    """Display list of available endpoints."""
    app.logger.info("Entering index endpoint")
    endpoints = [
        f'Endpoint: "{rule}" Methods: "{", ".join(rule.methods)}"'
        for rule in app.url_map.iter_rules()
    ]
    message = "Hello, World!<br>Available endpoints:<br>" + "<br>".join(endpoints)
    app.logger.info("Exiting index endpoint")
    return message