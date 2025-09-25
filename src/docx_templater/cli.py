import argparse
from csv_iterator import generate

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--template', required=True)
    parser.add_argument('--csv', required=True)
    parser.add_argument('--outdir', default='./output')
    parser.add_argument('--filename-pattern', default='{id}.docx')

    args = parser.parse_args()

    generate(
        template=args.template,
        csv=args.csv,
        outdir=args.outdir,
        filename_pattern=args.filename_pattern
    )
