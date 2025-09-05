import os
from flask import Flask
from app.data_ingestor import DataIngestor
from app.task_runner import ThreadPool
import logging
from logging.handlers import RotatingFileHandler

if not os.path.exists('results'):
    os.mkdir('results')

webserver = Flask(__name__)

if not os.path.exists('logs'):
    os.mkdir('logs')

# Configure rotating file handler with UTC timestamps
handler = RotatingFileHandler(
    'webserver.log',
    maxBytes=1024 * 1024,
    backupCount=5,
)
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    '%Y-%m-%d %H:%M:%S'
)
formatter.converter = logging.time.gmtime
handler.setFormatter(formatter)
webserver.logger.addHandler(handler)
webserver.logger.setLevel(logging.INFO)

webserver.tasks_runner = ThreadPool()
webserver.tasks_runner.set_logger(webserver.logger)
webserver.tasks_runner.start()

webserver.data_ingestor = DataIngestor("./nutrition_activity_obesity_usa_subset.csv")

webserver.job_counter = 1

from app import routes

webserver.logger.info("Flask application initialized successfully")