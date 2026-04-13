import json
import argparse
from pathlib import Path
import re
import sys


# Make DurdrawStructure imports available when running this file directly.
CURRENT_DIR = Path(__file__).resolve().parent
STRUCTURE_DIR = CURRENT_DIR / 'DurdrawStructure'
if str(STRUCTURE_DIR) not in sys.path:
	sys.path.insert(0, str(STRUCTURE_DIR))

from DurdrawStructure.ColorFormat import ColorPalette
from DurdrawStructure.DurdrawBuilder import DurdrawBuilder


DEFAULT_OUTPUT_JSON_FILE = 'result.json'
DEFAULT_MOVIE_TITLE = 'Imported animation'
DEFAULT_FRAMERATE = 12.0
DEFAULT_COLOR_PALETTE = ColorPalette.COLORS_16
DEFAULT_FRAME_DELAY = 0
DEFAULT_FRAME_EXTENSIONS = ('.txt',)


def _natural_sort_key(path: Path) -> list[object]:
	"""Sort frame_2.txt before frame_10.txt."""
	return [int(part) if part.isdigit() else part.lower() for part in re.split(r'(\d+)', path.name)]


def _collect_frame_files(input_dir: Path, extensions: tuple[str, ...]) -> list[Path]:
	files = [
		path
		for path in input_dir.iterdir()
		if path.is_file() and path.suffix.lower() in extensions
	]
	return sorted(files, key=_natural_sort_key)


def _read_frame_lines(frame_file: Path) -> list[str]:
	text = frame_file.read_text(encoding='utf-8')
	return text.splitlines()


def _normalize_frames(raw_frames: list[list[str]]) -> tuple[list[list[str]], int, int]:
	lines_count = max((len(frame) for frame in raw_frames), default=0)
	columns_count = max(
		(len(line) for frame in raw_frames for line in frame),
		default=0,
	)

	normalized_frames: list[list[str]] = []
	for frame in raw_frames:
		padded_lines = [line.ljust(columns_count) for line in frame]
		if len(padded_lines) < lines_count:
			padded_lines.extend([' ' * columns_count] * (lines_count - len(padded_lines)))
		normalized_frames.append(padded_lines)

	return normalized_frames, columns_count, lines_count


def build_durdraw_from_directory(
	input_directory: str,
	output_json_file: str,
	title: str,
	framerate: int,
	color_palette: ColorPalette,
	frame_delay: int,
	frame_extensions: tuple[str, ...],
) -> None:
	input_dir = Path(input_directory)
	if not input_dir.is_dir():
		raise FileNotFoundError(f'Input directory not found: {input_dir}')

	frame_files = _collect_frame_files(input_dir, frame_extensions)
	if not frame_files:
		raise ValueError(
			f'No frame files found in {input_dir}. Expected extensions: {frame_extensions}'
		)

	raw_frames = [_read_frame_lines(frame_file) for frame_file in frame_files]
	normalized_frames, columns_count, lines_count = _normalize_frames(raw_frames)

	if columns_count == 0 or lines_count == 0:
		raise ValueError('All frames are empty. Nothing to export.')

	builder = DurdrawBuilder()
	builder.set_title(title)
	builder.set_framerate(framerate)
	builder.set_color_format(color_palette)
	builder.set_columns_count(columns_count)
	builder.set_lines_count(lines_count)

	for frame_contents in normalized_frames:
		builder.add_frame(frame_contents, delay=frame_delay)

	output_path = Path(output_json_file)
	output_path.write_text(
		json.dumps(builder, ensure_ascii=False, indent=2),
		encoding='utf-8',
	)


def _parse_color_palette(value: str) -> ColorPalette:
	normalized = value.strip()
	if normalized == ColorPalette.COLORS_16.value:
		return ColorPalette.COLORS_16
	if normalized == ColorPalette.COLORS_256.value:
		return ColorPalette.COLORS_256
	raise argparse.ArgumentTypeError("color format must be '16' or '256'")


def _parse_extensions(value: str) -> tuple[str, ...]:
	parts = [part.strip().lower() for part in value.split(',') if part.strip()]
	if not parts:
		raise argparse.ArgumentTypeError('extensions list cannot be empty')

	normalized = []
	for part in parts:
		normalized.append(part if part.startswith('.') else f'.{part}')

	return tuple(normalized)


def parse_arguments() -> argparse.Namespace:
	parser = argparse.ArgumentParser(
		description='Scan a directory with text frames and build Durdraw JSON structure.',
		epilog=(
			'Example:\n'
			'  python main.py --input-directory /tmp/frames --output result.json '
			'--title "My animation" --framerate 15 --color-format 16 '
			'--frame-delay 0 --extensions .txt,.asc'
		),
		formatter_class=argparse.RawTextHelpFormatter,
	)

	parser.add_argument(
		'--input-directory',
		required=True,
		help='Path to directory with frame files.',
	)
	parser.add_argument(
		'--output',
		default=DEFAULT_OUTPUT_JSON_FILE,
		help=f'Output JSON file path (default: {DEFAULT_OUTPUT_JSON_FILE}).',
	)
	parser.add_argument(
		'--title',
		default=DEFAULT_MOVIE_TITLE,
		help=f'Animation title (default: {DEFAULT_MOVIE_TITLE}).',
	)
	parser.add_argument(
		'--framerate',
		type=float,
		default=DEFAULT_FRAMERATE,
		help=f'Frames per second (default: {DEFAULT_FRAMERATE}).',
	)
	parser.add_argument(
		'--color-format',
		type=_parse_color_palette,
		default=DEFAULT_COLOR_PALETTE,
		help='Color palette: 16 or 256 (default: 16).',
	)
	parser.add_argument(
		'--frame-delay',
		type=int,
		default=DEFAULT_FRAME_DELAY,
		help=f'Frame delay in ticks (default: {DEFAULT_FRAME_DELAY}).',
	)
	parser.add_argument(
		'--extensions',
		type=_parse_extensions,
		default=DEFAULT_FRAME_EXTENSIONS,
		help='Comma-separated ascii-art file extensions (default: .txt).',
	)

	return parser.parse_args()


if __name__ == '__main__':
	args = parse_arguments()

	build_durdraw_from_directory(
		input_directory=args.input_directory,
		output_json_file=args.output,
		title=args.title,
		framerate=args.framerate,
		color_palette=args.color_format,
		frame_delay=args.frame_delay,
		frame_extensions=args.extensions,
	)
	print(f'Animation JSON saved to {args.output}')
