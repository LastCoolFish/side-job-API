from enum import StrEnum

from sqlalchemy import Enum


class MessageEventKind(StrEnum):
    EDITED = "edited"
    REPLY = "reply"
    DELETED = "deleted"


class RequestStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ContactRole(StrEnum):
    AUTHOR = "autor"
    CONTACT = "kontact"


class VacancyStatus(StrEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class UserEventType(StrEnum):
    VACANCY_OPENED = "vacancy_opened"
    VACANCY_VIEW_ENDED = "vacancy_view_ended"
    CONTACT_OPENED = "contact_opened"


def enum_type(cls: type[StrEnum]) -> Enum:
    names = {
        MessageEventKind: "message_event_kind",
        RequestStatus: "openrouter_request_status",
        ContactRole: "vacancy_contact_role",
        VacancyStatus: "vacancy_status",
        UserEventType: "user_event_type",
    }
    return Enum(
        cls,
        name=names[cls],
        values_callable=lambda members: [item.value for item in members],
    )
