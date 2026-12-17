from flask_resources import BaseListSchema, MarshmallowSerializer
from flask_resources.serializers import JSONSerializer

from invenio_rdm_records.resources.serializers.datacite.schema import (
    DataCite43Schema as DataCiteSchema,
)


def vocabulary_label(value):
    """Return a display string for a vocabulary reference or plain text."""
    if isinstance(value, dict):
        title = value.get("title")
        if isinstance(title, dict):
            label = title.get("en") or next(iter(title.values()), None)
            if label:
                return str(label)
        if isinstance(title, str) and title:
            return title
        item_id = value.get("id")
        return str(item_id) if item_id else ""
    if value is None:
        return ""
    return str(value)


class DataCiteJSONSerializer(MarshmallowSerializer):
    """Marshmallow based DataCite serializer for cytometry records."""

    def __init__(self, **options):
        """Constructor."""
        super().__init__(
            format_serializer_cls=JSONSerializer,
            object_schema_cls=DataCiteSchema,
            list_schema_cls=BaseListSchema,
            schema_kwargs={},
            **options,
        )

    def dump_obj(self, obj, **kwargs):
        """Serialize one record and enrich with selected cytometry fields."""
        data = super().dump_obj(obj, **kwargs)
        metadata = (obj or {}).get("metadata") or {}
        if not isinstance(data, dict):
            return data

        descriptions = list(data.get("descriptions") or [])
        project = metadata.get("project_info") or {}
        if project.get("project_description"):
            descriptions.append(
                {
                    "description": project["project_description"],
                    "descriptionType": "Abstract",
                }
            )

        measurement = metadata.get("measurement") or {}
        purpose = vocabulary_label(measurement.get("purpose"))
        if purpose:
            descriptions.append(
                {
                    "description": purpose,
                    "descriptionType": "Methods",
                }
            )
        if measurement.get("interpretation_notes"):
            descriptions.append(
                {
                    "description": measurement["interpretation_notes"],
                    "descriptionType": "Other",
                }
            )
        if descriptions:
            data["descriptions"] = descriptions

        location = (metadata.get("sample_provenance") or {}).get("location") or {}
        place_parts = [
            location.get("locality_description"),
            location.get("country_or_region"),
        ]
        place = ", ".join(part for part in place_parts if part)
        geo = {}
        if place:
            geo["geoLocationPlace"] = place
        lat = location.get("latitude")
        lon = location.get("longitude")
        if lat is not None and lon is not None:
            geo["geoLocationPoint"] = {
                "pointLatitude": lat,
                "pointLongitude": lon,
            }
        if geo:
            data["geoLocations"] = [geo]

        subjects = list(data.get("subjects") or [])
        for taxon in (metadata.get("sample_provenance") or {}).get("taxon") or []:
            name = taxon.get("scientific_name") if isinstance(taxon, dict) else None
            if name:
                subjects.append({"subject": name})
        fluorochrome = vocabulary_label(
            (metadata.get("preparation_and_standard") or {}).get("fluorochrome")
        )
        if fluorochrome:
            subjects.append({"subject": f"fluorochrome: {fluorochrome}"})
        if subjects:
            data["subjects"] = subjects

        return data
