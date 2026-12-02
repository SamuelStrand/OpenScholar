from enum import StrEnum


class Category(StrEnum):
    SCHOLARSHIP = "scholarship"
    GRANT = "grant"
    INTERNSHIP = "internship"
    EXCHANGE = "exchange"
    FELLOWSHIP = "fellowship"
    SUMMER_SCHOOL = "summer_school"


class EducationLevel(StrEnum):
    UNDERGRADUATE = "undergraduate"
    GRADUATE = "graduate"
    DOCTORAL = "doctoral"
    ANY = "any"


class FundingType(StrEnum):
    FULLY_FUNDED = "fully_funded"
    PARTIALLY_FUNDED = "partially_funded"
    SELF_FUNDED = "self_funded"
    UNSPECIFIED = "unspecified"


class PublicationStatus(StrEnum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class VerificationStatus(StrEnum):
    UNVERIFIED = "unverified"
    VERIFIED = "verified"


class DeadlineStatus(StrEnum):
    UPCOMING = "upcoming"
    EXPIRED = "expired"
    ROLLING = "rolling"
    UNKNOWN = "unknown"


class CatalogSort(StrEnum):
    NEWEST = "newest"
    DEADLINE_ASC = "deadline_asc"
    DEADLINE_DESC = "deadline_desc"
    TITLE_ASC = "title_asc"


CATEGORY_LABELS = {
    Category.SCHOLARSHIP: "Scholarships",
    Category.GRANT: "Grants",
    Category.INTERNSHIP: "Internships",
    Category.EXCHANGE: "Exchanges",
    Category.FELLOWSHIP: "Fellowships",
    Category.SUMMER_SCHOOL: "Summer schools",
}
