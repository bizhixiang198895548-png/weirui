class AppError(Exception):
    """Base application error."""


class ProjectError(AppError):
    """Base error for project open/save/recovery flows."""


class ProjectNotFoundError(ProjectError):
    """Raised when a requested project file does not exist."""


class ProjectReadError(ProjectError):
    """Raised when a project file cannot be read or parsed."""


class ProjectWriteError(ProjectError):
    """Raised when a project file cannot be written."""


class ProjectCompatibilityError(ProjectError):
    """Raised when a legacy payload cannot be upgraded safely."""


class ProjectFormatError(ProjectError):
    """Raised when a project file is malformed or unsupported."""


class ValidationError(AppError):
    """Raised when user or project data is invalid."""


class ImportErrorBase(AppError):
    """Base error for point import flows."""


class ImportDependencyError(ImportErrorBase):
    """Raised when an optional import dependency is missing."""


class ImportFormatError(ImportErrorBase):
    """Raised when an import file is malformed or unsupported."""


class ImportReadError(ImportErrorBase):
    """Raised when an import file cannot be read."""


class ExportError(AppError):
    """Raised when export fails."""


class ExportDependencyError(ExportError):
    """Raised when an optional export dependency is missing."""


class ExportWriteError(ExportError):
    """Raised when an export target cannot be written."""
