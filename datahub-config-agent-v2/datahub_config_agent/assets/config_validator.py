import re


SUPPORTED_FORMATS = {
    "csv",
    "txt",
    "excel",
    "orc",
    "avro",
    "parquet",
    "json",
    "delta"
}

SUPPORTED_BRONZE_MODES = {
    "append",
    "overwrite"
}

SUPPORTED_SILVER_MODES = {
    "append",
    "overwrite",
    "scd1"
}

SUPPORTED_DQ_CHECKS = {
    "null_check",
    "duplicate_check",
    "datatype_check"
}

SUPPORTED_DQ_ACTIONS = {
    "quarantine",
    "fail",
    "warn"
}

SUPPORTED_TRANSFORMATIONS = {
    "trim",
    "initcap"
}

SUPPORTED_DATA_TYPES = {
    "string",
    "integer",
    "long",
    "double",
    "boolean",
    "date",
    "timestamp"
}


def require_keys(config, required_keys, section):
    """
    Validate mandatory keys in a configuration section.
    """

    if not isinstance(config, dict):
        raise ValueError(
            f"{section} must be a dictionary"
        )

    missing_keys = [
        key for key in required_keys
        if key not in config
    ]

    if missing_keys:
        raise ValueError(
            f"Missing keys in {section}: {missing_keys}"
        )


def validate_identifier(value, field):
    """
    Validate a simple catalog, schema, table or column name.
    """

    if not isinstance(value, str) or not re.fullmatch(
        r"[A-Za-z_][A-Za-z0-9_]*", value
    ):
        raise ValueError(
            f"Invalid identifier in {field}: {value}"
        )


def validate_boolean(value, field):
    """
    Validate a YAML boolean value.
    """

    if not isinstance(value, bool):
        raise ValueError(
            f"{field} must be true or false"
        )


def validate_columns(columns, schema_columns, section):
    """
    Verify that configured columns exist in the schema.
    """

    if not isinstance(columns, list) or not columns:
        raise ValueError(
            f"{section} must contain a non-empty column list"
        )

    for column in columns:

        validate_identifier(column, section)

        if column not in schema_columns:
            raise ValueError(
                f"Unknown column in {section}: {column}"
            )

    if len(columns) != len(set(columns)):
        raise ValueError(
            f"Repeated columns in {section}"
        )


def validate_data_type(data_type):
    """
    Validate supported target data types.
    """

    if not isinstance(data_type, str):
        raise ValueError("Datatype must be a string")

    if data_type in SUPPORTED_DATA_TYPES:
        return

    decimal_match = re.fullmatch(
        r"decimal\((\d+),(\d+)\)",
        data_type
    )

    if decimal_match:

        precision = int(decimal_match.group(1))
        scale = int(decimal_match.group(2))

        if 1 <= precision <= 38 and 0 <= scale <= precision:
            return

    raise ValueError(
        f"Unsupported datatype: {data_type}"
    )


def validate_environment(environment_config):
    """
    Validate environment-level configuration.
    """

    require_keys(
        environment_config,
        [
            "environment",
            "catalog",
            "schemas",
            "volumes",
            "audit"
        ],
        "environment"
    )

    validate_identifier(
        environment_config["catalog"],
        "catalog"
    )

    require_keys(
        environment_config["schemas"],
        [
            "landing",
            "bronze",
            "silver",
            "audit",
            "quarantine"
        ],
        "schemas"
    )

    for name in environment_config["schemas"].values():
        validate_identifier(name, "schemas")

    require_keys(
        environment_config["volumes"],
        [
            "source_files",
            "config_files",
            "archive_files",
            "checkpoints",
            "rejected_files"
        ],
        "volumes"
    )

    for key, path in environment_config["volumes"].items():

        if not isinstance(path, str) or not path.startswith(
            "/Volumes/"
        ):
            raise ValueError(
                f"Invalid volume path: {key}"
            )

        if ".." in path.split("/"):
            raise ValueError(
                f"Invalid volume path: {path}"
            )

    require_keys(
        environment_config["audit"],
        [
            "execution_table",
            "step_table",
            "file_table",
            "watermark_table"
        ],
        "environment.audit"
    )

    for table in environment_config["audit"].values():

        if not isinstance(table, str):
            raise ValueError("Invalid audit table name")

        parts = table.split(".")

        if len(parts) != 3:
            raise ValueError(
                f"Expected fully qualified table: {table}"
            )

        for part in parts:
            validate_identifier(part, "audit table")


def validate_pipeline(pipeline_config):
    """
    Validate pipeline-level configuration.
    """

    require_keys(
        pipeline_config,
        [
            "version",
            "pipeline",
            "source",
            "schema",
            "bronze",
            "data_quality",
            "transformations",
            "silver",
            "quarantine",
            "audit",
            "checkpoint",
            "archive",
            "schedule"
        ],
        "pipeline configuration"
    )

    if type(pipeline_config["version"]) is not int \
            or pipeline_config["version"] != 1:
        raise ValueError(
            "Unsupported configuration version"
        )

    # Validate pipeline identity

    pipeline = pipeline_config["pipeline"]

    require_keys(
        pipeline,
        ["name", "description", "enabled"],
        "pipeline"
    )

    validate_identifier(
        pipeline["name"],
        "pipeline.name"
    )

    # Validate enabled flags

    enabled_sections = [
        "pipeline",
        "bronze",
        "data_quality",
        "transformations",
        "silver",
        "quarantine",
        "audit",
        "checkpoint",
        "archive",
        "schedule"
    ]

    for section in enabled_sections:

        require_keys(
            pipeline_config[section],
            ["enabled"],
            section
        )

        validate_boolean(
            pipeline_config[section]["enabled"],
            f"{section}.enabled"
        )

    # Validate source configuration

    source = pipeline_config["source"]

    require_keys(
        source,
        [
            "type",
            "format",
            "directory",
            "file_pattern",
            "options"
        ],
        "source"
    )

    if source["type"] != "file":
        raise ValueError(
            "Only file-based ingestion is supported"
        )

    if source["format"] not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported format: {source['format']}"
        )

    directory = source["directory"]

    if not isinstance(directory, str) or not directory \
            or directory.startswith("/") \
            or any(
                part in ("", ".", "..")
                for part in directory.split("/")
            ) \
            or not re.fullmatch(r"[A-Za-z0-9_/-]+", directory):

        raise ValueError("Invalid source directory")

    pattern = source["file_pattern"]

    if not isinstance(pattern, str) or not pattern \
            or "/" in pattern or "\\" in pattern \
            or pattern in (".", ".."):

        raise ValueError("Invalid file pattern")

    require_keys(
        source["options"],
        ["header", "delimiter", "inferSchema", "encoding"],
        "source.options"
    )

    validate_boolean(
        source["options"]["header"],
        "source.options.header"
    )

    validate_boolean(
        source["options"]["inferSchema"],
        "source.options.inferSchema"
    )

    if source["options"]["inferSchema"]:
        raise ValueError(
            "Initial CSV ingestion requires inferSchema=false"
        )

    # Validate schema configuration

    schema = pipeline_config["schema"]

    require_keys(
        schema,
        ["enforcement", "evolution", "columns"],
        "schema"
    )

    validate_boolean(
        schema["enforcement"],
        "schema.enforcement"
    )

    validate_boolean(
        schema["evolution"],
        "schema.evolution"
    )

    if schema["evolution"]:
        raise ValueError(
            "Schema evolution is not yet supported"
        )

    if not isinstance(schema["columns"], list) \
            or not schema["columns"]:
        raise ValueError(
            "Schema must contain column definitions"
        )

    schema_columns = []

    for column in schema["columns"]:

        require_keys(
            column,
            ["name", "type", "nullable"],
            "schema.columns"
        )

        validate_identifier(
            column["name"],
            "schema.columns.name"
        )

        validate_data_type(column["type"])

        validate_boolean(
            column["nullable"],
            "schema.columns.nullable"
        )

        schema_columns.append(column["name"])

    if len(schema_columns) != len(set(schema_columns)):
        raise ValueError(
            "Duplicate column names in schema"
        )

    # Validate Bronze configuration

    bronze = pipeline_config["bronze"]

    require_keys(
        bronze,
        ["table", "write_mode", "metadata"],
        "bronze"
    )

    validate_identifier(bronze["table"], "bronze.table")

    if bronze["write_mode"] not in SUPPORTED_BRONZE_MODES:
        raise ValueError(
            f"Invalid Bronze mode: {bronze['write_mode']}"
        )

    require_keys(
        bronze["metadata"],
        ["enabled"],
        "bronze.metadata"
    )

    validate_boolean(
        bronze["metadata"]["enabled"],
        "bronze.metadata.enabled"
    )

    # Validate data quality configuration

    data_quality = pipeline_config["data_quality"]

    require_keys(
        data_quality,
        ["checks"],
        "data_quality"
    )

    if not isinstance(data_quality["checks"], list):
        raise ValueError("DQ checks must be a list")

    check_names = set()

    for check in data_quality["checks"]:

        require_keys(
            check,
            ["name", "type", "threshold", "action"],
            "data_quality.checks"
        )

        validate_identifier(check["name"], "DQ check name")

        if check["name"] in check_names:
            raise ValueError("Duplicate DQ check name")

        check_names.add(check["name"])

        if check["type"] not in SUPPORTED_DQ_CHECKS:
            raise ValueError(
                f"Unsupported DQ check: {check['type']}"
            )

        if type(check["threshold"]) is not int \
                or check["threshold"] < 0:

            raise ValueError(
                "DQ threshold must be a non-negative integer"
            )

        if check["action"] not in SUPPORTED_DQ_ACTIONS:
            raise ValueError(
                f"Invalid DQ action: {check['action']}"
            )

        if check["type"] in {
            "null_check", "duplicate_check"
        }:

            validate_columns(
                check.get("columns"),
                schema_columns,
                check["name"]
            )

        if check["type"] == "duplicate_check":

            if check.get("duplicate_policy") \
                    != "keep_one_identical":

                raise ValueError(
                    "Unsupported duplicate policy"
                )

        if data_quality["enabled"] \
                and check["action"] == "quarantine" \
                and not pipeline_config["quarantine"]["enabled"]:

            raise ValueError(
                "Quarantine action requires quarantine enabled"
            )

    # Validate transformation configuration

    transformations = pipeline_config["transformations"]

    require_keys(
        transformations,
        ["rules"],
        "transformations"
    )

    if not isinstance(transformations["rules"], list):
        raise ValueError(
            "Transformation rules must be a list"
        )

    for rule in transformations["rules"]:

        require_keys(
            rule,
            ["type", "columns"],
            "transformation rule"
        )

        if rule["type"] not in SUPPORTED_TRANSFORMATIONS:
            raise ValueError(
                f"Unsupported transformation: {rule['type']}"
            )

        validate_columns(
            rule["columns"],
            schema_columns,
            "transformations"
        )

    # Validate Silver configuration

    silver = pipeline_config["silver"]

    require_keys(
        silver,
        ["table", "write_mode"],
        "silver"
    )

    validate_identifier(silver["table"], "silver.table")

    if silver["write_mode"] not in SUPPORTED_SILVER_MODES:
        raise ValueError(
            f"Invalid Silver mode: {silver['write_mode']}"
        )

    if silver["write_mode"] == "scd1":

        validate_columns(
            silver.get("primary_keys"),
            schema_columns,
            "silver.primary_keys"
        )

    # Validate quarantine configuration

    quarantine = pipeline_config["quarantine"]

    require_keys(
        quarantine,
        ["table"],
        "quarantine"
    )

    validate_identifier(
        quarantine["table"],
        "quarantine.table"
    )

    # Validate checkpoint configuration

    checkpoint = pipeline_config["checkpoint"]

    require_keys(
        checkpoint,
        ["strategy"],
        "checkpoint"
    )

    if checkpoint["enabled"]:

        if checkpoint["strategy"] != "file_tracking":
            raise ValueError(
                "Only file_tracking is supported"
            )

        if not pipeline_config["audit"]["enabled"]:
            raise ValueError(
                "File tracking requires audit enabled"
            )

    # Validate schedule configuration

    schedule = pipeline_config["schedule"]

    if schedule["enabled"]:

        require_keys(
            schedule,
            ["cron", "timezone"],
            "schedule"
        )


def validate_config(environment_config, pipeline_config):
    """
    Main entry point for configuration validation.
    """

    validate_environment(environment_config)

    validate_pipeline(pipeline_config)

    return True
