# backend/common/audit/service.py

import logging
from audit.models import AuditLog

logger = logging.getLogger(__name__)


def log_action(
    *,
    actor=None,
    action: str,
    entity_type: str,
    entity_id=None,
    metadata: dict = None
):
    try:
        AuditLog.objects.create(
            actor=actor,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            metadata=metadata or {}
        )
    except Exception as e:
        logger.error(f"Audit log failed: {e}")
