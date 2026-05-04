# Audit Data

`audit_main.csv` and `audit_seed.csv` are intentionally header-only until human authors
manually code paper records. Codex may validate and summarize these files, but should not
invent or alter coded audit values unless explicitly instructed to fix schema-invalid
formatting.

Use `audit_seed_template.csv` as a six-row authoring helper for the first seed audit.
The template rows are not coded evidence. Replace blank fields with manually inspected
paper metadata and coding judgments before validation.
