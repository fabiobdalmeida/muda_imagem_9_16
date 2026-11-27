import argparse
import sys
from pathlib import Path

from .conversion import DEFAULT_COLOR, DEFAULT_INPUT, DEFAULT_OUTPUT, MODES, convert_images


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Converte imagens para 1080 × 1920 (9:16).")
    parser.add_argument(
        "inputs", metavar="ENTRADA", type=Path, nargs="*",
        help="Arquivos ou pastas. Padrão: input_images.",
    )
    parser.add_argument(
        "-o", "--output", type=Path, default=DEFAULT_OUTPUT, metavar="PASTA",
        help="Pasta de destino. Padrão: output_images.",
    )
    parser.add_argument(
        "-m", "--mode", choices=MODES, default="crop",
        help="crop: corte central; blur: fundo desfocado; pad: barras coloridas. Padrão: crop.",
    )
    parser.add_argument(
        "--color", default=DEFAULT_COLOR, metavar="COR",
        help="Cor das barras no modo pad, por exemplo '#243447'. Padrão: preto.",
    )
    args = parser.parse_intermixed_args(argv)
    try:
        result = convert_images(
            args.inputs or [DEFAULT_INPUT], args.output, mode=args.mode, color=args.color,
        )
    except ValueError:
        parser.error(f"Cor inválida: {args.color}")

    for path in result.saved:
        print(f"Imagem salva em {path}")
    for error in result.errors:
        print(error, file=sys.stderr)
    if result.skipped:
        print(f"Arquivos ignorados: {result.skipped}")
    if not result.saved and not result.errors:
        print("Nenhuma imagem compatível encontrada.")
    return int(bool(result.errors))


if __name__ == "__main__":
    raise SystemExit(main())
