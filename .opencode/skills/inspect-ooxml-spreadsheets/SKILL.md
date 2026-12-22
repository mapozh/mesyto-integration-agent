---
name: inspect-ooxml-spreadsheets
description: Use when source requirements or metadata are contained in XLSX/XLSM/other OOXML spreadsheet packages, especially when workbook UI, graphics, or extended data validation may carry evidence.
---

# Inspect OOXML spreadsheets without losing source evidence

Use this skill before or during metadata extraction when an OOXML spreadsheet is
in scope. Work only from the frozen source copy. Treat the workbook as a package
of related parts, not just visible cell values or one library's object model.

## Preflight

1. Verify and record the source file's SHA-256, byte size, format, source version
   (or `not stated`), and freeze/provenance status. Do not save or modify the
   workbook.
2. Inventory ZIP members, relationships, and content types. Map workbook sheets
   to worksheet part paths using `workbook.xml` and relationship files; do not
   assume sheet index equals filename.
3. Check available interpreters/libraries and versions before use. Prefer a
   read-only workflow and inspect raw XML alongside a spreadsheet library when
   available. Record unavailable tools; do not install dependencies without
   explicit authorization.

## Inspect relevant package parts

Inspect parts according to the workbook's relationship graph and scope, as
applicable:

- workbook and worksheet XML, worksheet relationships, shared strings, styles,
  tables, defined names, and workbook/document properties;
- ordinary and extension-based validation rules, including `dataValidations`,
  `extLst`, and namespaced extension elements (for example x14 validation
  declarations); record formula, target cell range, allow-blank/error behavior,
  and the exact part/element locator;
- drawings and relationships, charts, shapes, text boxes, images, comments,
  notes, hyperlinks, embedded objects, and other visual or explanatory elements
  relevant to fields, constraints, grouping, or order;
- external links, connections, custom XML, metadata parts, and hidden/very-hidden
  sheets when present and relevant. Record opaque, undecoded, or inaccessible
  parts as unresolved rather than inferring their meaning.

Inspect graphical text and workbook display context where these affect a field
label or source organization. A screenshot/UI rendering supplements raw package
evidence; it does not replace exact OOXML locators. Keep sheet name/cell address,
package part/relationship, element/attribute, and evidence quote separate.

## Interpretation limits

- Preserve workbook-declared validation separately from library behavior,
  spreadsheet-application runtime enforcement, and server-side acceptance.
- A list source is evidence of a declared list association, not automatically a
  complete vocabulary or closed accepted-value set.
- Styles, colors, protection, comments, examples, formulas, and UI controls are
  implementation/source evidence. Do not label a field required or invent a
  field definition unless the source explicitly or unambiguously establishes the
  claim; record interpretations and uncertainty.
- Do not infer hidden content from opaque package bytes or treat a failed parser
  as proof that a part is irrelevant.

## Output and validation

Return exact source-grounded observations to the caller in the canonical
metadata-extraction V3 artifacts. Add source coverage rows for relevant package
parts and explicitly inventory unchecked/opaque components. Preserve constraints
and their source-defined force (prohibition, requirement, recommendation,
optional behavior, or implementation observation); never normalize these into
one generic allowed-values statement. Record tool versions, commands, limitations,
and the exact frozen source hash in the run manifest/validation report.
