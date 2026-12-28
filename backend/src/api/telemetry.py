import os 
import logging
from azure.monitor.opentelemetry import configure_azure_monitor

logger = logging.getLogger("video-compliance.-telemetry")

def setup_telemetry():
    '''initilizes Azure Monitor OpenTelemetry'''
    connection_string = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING")
    if not connection_string:
        logger.warning("No instrumentation key found. Telemetry is disabled.")
        return 
    try:
        configure_azure_monitor(connection_string=connection_string, logger_name = "video-compliance-tracker")
        logger.info("Azure Monitor Tracking enabled and connected.")
    except Exception as e:
        logger.error(f"Failed to initialize Azure Monitor: {e}")