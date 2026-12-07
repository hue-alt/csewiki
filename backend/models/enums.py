from enum import StrEnum

# tables from database


class UserType(StrEnum):
    ADMIN = "admin"
    USER = "user"
    MODERATOR = "moderator"


class UniCycle(StrEnum):
    BACHELOR = "bachelor"
    MASTER = "master"
    PHD = "phd"


class SubjectType(StrEnum):
    CORE = "core"
    TRACK = "track"
    ELECTIVE = "elective"


class PageType(StrEnum):
    SUBJECT_OVERVIEW = "subject_overview"
    SUBJECT_SUBPAGE = "subject_subpage"
    SYSTEM_PAGE = "system_page"


class ChartType(StrEnum):
    BAR = "bar"
    PIE = "pie"
    LINE = "line"
    IMAGE = "image"


class MediaType(StrEnum):
    IMAGE = "image"
    DOCUMENT = "document"


class TeacherType(StrEnum):
    LECTURER = "lecturer"
    TEACHER = "teacher"
    LAB = "lab"


class BanCause(StrEnum):
    SPAM = "spam"
    INAPPROPRIATE_CONTENT = "inappropriate_content"
    NOT_STUDENT_ANYMORE = "not_student_anymore"
    VANDALISM = "vandalism"
    OTHER = "other"


class ModeratorAction(StrEnum):
    BAN_USER = "ban_user"
    UNBAN_USER = "unban_user"
    HIDE_OPINION = "hide_opinion"
    RESTORE_OPINION = "restore_opinion"
    DELETE_PAGE = "delete_page"
    RESTORE_PAGE = "restore_page"
    DELETE_CHART = "delete_chart"
    DELETE_MEDIA = "delete_media"
    CHANGE_ROLE = "change_role"


class ModeratorTargets(StrEnum):
    USER = "user"
    OPINION = "opinion"
    PAGE = "page"
    CHART = "chart"
    MEDIA = "media"


class MediaContent(StrEnum):
    LITERATURE = "literature"
    LECTURE = "lecture"
    CLASSES = "classes"
    LABORATORY_CLASSES = "laboratory_classes"
    SEMINAR = "seminar"
    PROJECT_CLASSES = "project_classes"
    RETAKE = "retake"
    EXAM = "exam"
    WYSIWYG_IMAGE = "wysiwyg_image"
    CHART = "chart"
    OTHER = "other"
