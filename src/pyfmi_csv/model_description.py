"""Emit the FMI 2.0 ``modelDescription.xml`` for a CSV model.

The shared FMI emitter in ``pyfmi_interfaces`` owns the document.
"""

from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

import pyfmi_interfaces

from .model import CsvModelDescription

_DEFAULT_CSV_PATH_START = object()


def build_model_description_xml(
    model: CsvModelDescription,
    csv_path_start: object = _DEFAULT_CSV_PATH_START,
) -> str:
    if csv_path_start is _DEFAULT_CSV_PATH_START:
        csv_path_start = model.packaged_csv_path

    return _build_shared_model_description_xml(model, csv_path_start)


def _build_shared_model_description_xml(
    model: CsvModelDescription,
    csv_path_start: object,
) -> str:
    """Render the document through the shared ``pyfmi_interfaces`` emitter.

    ``modelName`` and ``guid`` come from the ``ExportIdentity``, so the CSV
    model's name and deterministic guid are preserved. ``modelIdentifier`` is
    the component name, the CSV model's sanitized identifier.
    """

    variables = [
        pyfmi_interfaces.Variable(
            name=model.csv_path_parameter,
            type_name="String",
            causality="parameter",
            variability="fixed",
            value_reference=0,
            index=1,
            description=None,
            member=model.csv_path_parameter,
            start=None if csv_path_start is None else str(csv_path_start),
            start_text=None if csv_path_start is None else str(csv_path_start),
        )
    ]
    for signal in model.outputs:
        variables.append(
            pyfmi_interfaces.Variable(
                name=signal.name,
                type_name=signal.signal_type.value,
                causality="output",
                variability=(
                    "continuous" if signal.signal_type.value == "Real" else "discrete"
                ),
                value_reference=signal.value_reference,
                index=signal.value_reference + 1,
                description=None,
                member=signal.name,
            )
        )

    component = pyfmi_interfaces.Component(
        name=model.model_identifier,
        doc=None,
        parameters=(),
        ports=(),
        variables=tuple(variables),
        attributes=(),
    )
    reduction = pyfmi_interfaces.Reduction(
        component=component,
        identity=pyfmi_interfaces.ExportIdentity(model_name=model.model_name, guid=model.guid),
        package="",
        experiment=None,
    )

    with TemporaryDirectory(prefix="pyfmi_csv_fmi_") as temporary_root:
        written = pyfmi_interfaces.generate_model_description(reduction, Path(temporary_root))
        return written[0].read_text(encoding="utf-8")
