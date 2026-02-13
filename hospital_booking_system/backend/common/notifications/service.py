# backend/common/notifications/service.py

import logging

logger = logging.getLogger(__name__)


def notify(event_type: str, payload: dict):
    """
    Central notification hook.
    Later this can fan out to SMS, Email, Push, etc.
    """

    logger.info("NOTIFICATION EVENT")
    logger.info(f"Event: {event_type}")
    logger.info(f"Payload: {payload}")

    # Placeholder hooks (future)
    # send_sms(payload)
    # send_email(payload)
    # send_push(payload)

    return True
