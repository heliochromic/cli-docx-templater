# cli-docx-templater

A Python tool for generating Word documents from templates using CSV data.

## Features

- Replace placeholders in Word documents with data from CSV files
- Support for `{{variable}}`, `{variable}`, `{{ variable }}` or `{ variable }` placeholder formats
- Custom filename patterns using CSV column values
- Automatic ID column generation if missing
- Empty value handling (removes placeholder braces)

## Installation

```bash
git clone https://github.com/heliochromic/cli-docx-templater
pip install -r requirements.txt
```

## Usage

### Command Line

```bash
python src/docx_templater/cli.py --template samples/template.docx --csv samples/data.csv --outdir ./output --filename-pattern "report_{id}.docx"
```

### Arguments

- `--template`: Path to Word template file (required)
- `--csv`: Path to CSV data file (required)
- `--outdir`: Output directory (default: ./output)
- `--filename-pattern`: Filename pattern using CSV columns (default: {id}.docx)

### Examples

Basic usage:
```bash
python cli.py --template template.docx --csv data.csv
```

Custom output directory:
```bash
python cli.py --template template.docx --csv data.csv --outdir ./generated
```

Custom filename pattern:
```bash
python cli.py --template template.docx --csv data.csv --filename-pattern "NDA_{side1_name_en}_{year}.docx"
```

## Template Format

Use placeholders in your Word template:
- `{{variable}}`, `{variable}`, `{{ variable }}` or `{ variable }`
- Variable names must match CSV column headers
- Missing or empty values will be replaced with empty strings

## CSV Format

- First row should contain column headers
- Headers will be used as variable names in templates
- If no `id` column exists, one will be automatically generated

## Output

The tool will:
1. Generate one Word document per CSV row
2. Report found placeholders and any missing columns
3. Show count of generated files