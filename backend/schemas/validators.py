from pydantic import BaseModel


def ensureNonNullableFields(model: BaseModel, nonNullableFields: tuple[str, ...]) -> None:
    """Reject explicit None values on fields backed by non-nullable DB columns."""
    for fieldName in nonNullableFields:
        if fieldName in model.model_fields_set and getattr(model, fieldName) is None:
            raise ValueError(f"{fieldName} cannot be null.")
