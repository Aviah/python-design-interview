class StatsReporterError(Exception):
    ...


class ResourceError(StatsReporterError):
    """Couldn't get the resource"""


class ExtractError(StatsReporterError):
    """Could not extract the number sequence from the resource"""


class StatCalculationError(StatsReporterError):
    """Could not calculate the stat from the number sequence"""


class FormatError(StatsReporterError):
    """Could not format the report"""


class ExportError(StatsReporterError):
    """Could not export report"""


class ValidationError(StatsReporterError):
    """"The list on numbers failed validation"""