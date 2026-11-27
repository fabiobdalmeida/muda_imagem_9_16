from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageColor, ImageFilter, ImageOps

SIZE = (1080, 1920)
DEFAULT_INPUT = Path("input_images")
DEFAULT_OUTPUT = Path("output_images")
DEFAULT_COLOR = "#000000"
MODES = ("crop", "blur", "pad")
INPUT_EXTENSIONS = {".bmp", ".gif", ".jpeg", ".jpg", ".png", ".tif", ".tiff", ".webp"}
OUTPUT_FORMATS = {
    ".jpeg": ("JPEG", {"quality": 95}),
    ".jpg": ("JPEG", {"quality": 95}),
    ".png": ("PNG", {}),
    ".webp": ("WEBP", {"quality": 92}),
}


@dataclass
class ConversionResult:
    saved: list[Path] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    skipped: int = 0


def _render_image(image: Image.Image, mode: str, color: tuple[int, int, int]) -> Image.Image:
    image = ImageOps.exif_transpose(image).convert("RGBA")
    if mode == "crop":
        return ImageOps.fit(image, SIZE, method=Image.Resampling.LANCZOS)

    if mode == "blur":
        background = Image.new("RGBA", SIZE, DEFAULT_COLOR)
        cover = ImageOps.fit(image, SIZE, method=Image.Resampling.LANCZOS)
        background.alpha_composite(cover)
        background = background.filter(ImageFilter.GaussianBlur(45))
    else:
        background = Image.new("RGBA", SIZE, color)

    scale = min(SIZE[0] / image.width, SIZE[1] / image.height)
    width = max(1, round(image.width * scale))
    height = max(1, round(image.height * scale))
    foreground = image.resize((width, height), Image.Resampling.LANCZOS)
    offset = ((SIZE[0] - width) // 2, (SIZE[1] - height) // 2)
    background.alpha_composite(foreground, offset)
    return background


def _save_image(image: Image.Image, source: Path, output_dir: Path) -> Path:
    extension = source.suffix.lower()
    if extension not in OUTPUT_FORMATS:
        extension = ".png"
    image_format, options = OUTPUT_FORMATS[extension]
    if image_format == "JPEG":
        opaque_image = Image.new("RGBA", SIZE, DEFAULT_COLOR)
        opaque_image.alpha_composite(image)
        image = opaque_image.convert("RGB")

    number = 1
    while True:
        suffix = "" if number == 1 else f"_{number}"
        destination = output_dir / f"{source.stem}{suffix}{extension}"
        try:
            stream = destination.open("xb")
        except FileExistsError:
            number += 1
            continue

        try:
            with stream:
                image.save(stream, format=image_format, **options)
        except BaseException:
            destination.unlink(missing_ok=True)
            raise
        return destination


def _collect_images(inputs: list[Path], result: ConversionResult) -> list[Path]:
    sources = []
    seen = set()
    for path in inputs:
        try:
            if path.is_dir():
                candidates = sorted(
                    (item for item in path.iterdir() if item.is_file()),
                    key=lambda item: item.name.casefold(),
                )
            elif path.is_file():
                candidates = [path]
            else:
                result.errors.append(f"{path}: arquivo ou pasta não encontrado.")
                continue

            for candidate in candidates:
                resolved = candidate.resolve()
                if resolved in seen:
                    continue
                seen.add(resolved)
                if candidate.suffix.lower() in INPUT_EXTENSIONS:
                    sources.append(candidate)
                else:
                    result.skipped += 1
        except (OSError, RuntimeError) as error:
            result.errors.append(f"{path}: {error}")
    return sources


def convert_images(
    inputs: list[Path],
    output_dir: Path,
    *,
    mode: str = "crop",
    color: str = DEFAULT_COLOR,
) -> ConversionResult:
    if mode not in MODES:
        raise ValueError(f"Modo inválido: {mode}")
    fill = ImageColor.getcolor(color, "RGB")
    result = ConversionResult()
    sources = _collect_images(inputs, result)
    if not sources:
        return result

    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        result.errors.append(f"{output_dir}: {error}")
        return result

    for source in sources:
        try:
            with Image.open(source) as image:
                rendered = _render_image(image, mode, fill)
            result.saved.append(_save_image(rendered, source, output_dir))
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
            result.errors.append(f"{source}: {error}")
    return result
