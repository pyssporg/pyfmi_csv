---
id: INFO-004
type: info
title: modelDescription emission
summary: model_description.py emits through the required pyfmi_interfaces dependency.
date: 2026-12-09
status: current
---

# modelDescription emission

`src/pyfmi_csv/model_description.py` emits `modelDescription.xml` through
`pyfmi_interfaces`, a required runtime dependency.

- **Ownership:** `CsvModelDescription` is the only input. The writer maps its
  parameter and outputs to `pyfmi_interfaces.Component`/`Variable` and calls
  `generate_model_description`, so variable order, names, value references,
  causality, variability, and `modelIdentifier` are preserved.
- **Shared identity:** the writer passes the CSV model name and deterministic
  guid through `ExportIdentity`, and the sanitized `model_identifier` as the
  component name, so `modelName`, `guid`, and `modelIdentifier` are preserved.
- **Emitter attributes:** `pyfmi_interfaces` stamps
  `generationTool`/`generationDateAndTime`, emits `InitialUnknowns`, and omits
  `canHandleVariableCommunicationStepSize`.
- **Evidence:** `tests/unit/test_model_description.py` pins the shared interface
  contract; the FMPy end-to-end tests pass.
