import os
import pandas as pd
from templater import template_docx


def generate(csv: str, template: str, outdir: str, filename_pattern: str):
    df = pd.read_csv(csv)

    if 'id' not in df.columns:
        df['id'] = range(len(df))

    columns = set(df.columns)
    variables = set()

    for i, row in df.iterrows():
        row_dict = row.to_dict()

        filename = filename_pattern.format(**row_dict)
        output_path = os.path.join(outdir, filename)

        row_variables = template_docx(
            template, output_path, filename, row_dict)
        variables.update(row_variables)
    intersection = variables.difference(columns)

    print(f'Checkout set of placeholders found in this template {variables}')

    if len(intersection) == 0:
        print(f'{len(df['id'])} files generated')
        print('Go and checkout generated files!')
    else:
        print(
            f"We tried our best but we can't find columns for these variables: {list(intersection)}")
