import logging

from ColorFormat import ColorPalette


class DurdrawBuilder(dict):

    FORMAT_VERSION = 7
    ENCODING = 'utf-8'
    ARTIST = "Lord Laminat's durdraw importer"


    def __init__(self) -> None:
        super().__init__()
        self.__init_structure()

    
    def __init_structure(self) -> None:

        # set structure root
        self['DurMovie'] = dict()

        # make root alias
        self.root: dict[str, any] = self['DurMovie']
        
        # set structure
        self.root['formatVersion'] = self.FORMAT_VERSION
        self.root['colorFormat'] = ColorPalette.COLORS_16.value
        self.root['encoding'] = self.ENCODING
        self.root['name'] = ''
        self.root['artist'] = self.ARTIST
        self.root['framerate'] = None
        self.root['columns'] = None
        self.root['lines'] = None
        self.root['frames'] = []
    

    def set_title(self, title: str) -> None:
        self.root['name'] = title


    def set_framerate(self, framerate: float) -> None:
        self.root['framerate'] = float(framerate)

    
    def set_color_format(self, color_format: ColorPalette) -> None:
        self.root['colorFormat'] = color_format.value


    def set_columns_count(self, columns: int) -> None:
        self.root['columns'] = columns
        self.root['sizeX'] = columns


    def set_lines_count(self, lines: int) -> None:
        self.root['lines'] = lines
        self.root['sizeY'] = lines


    def add_frame(self, contents: list[str], delay: int = 0) -> None:
        frame = dict()
        frame['frameNumber'] = len(self.root['frames']) + 1
        frame['delay'] = delay

        if (self.validate_frame_contents(contents)):
            frame['contents'] = contents
        else:
            logging.warning(
                f"skipping frame {frame['frameNumber']}: invalid frame contents"
            )

        color_map = []
        for _1 in range(self.root['columns']):
            column = []
            for _2 in range(self.root['lines']):
                column.append([8, 0])
            color_map.append(column)
        frame['colorMap'] = color_map

        self.root['frames'].append(frame)


    def validate_frame_contents(self, contents: list[str]) -> bool:
        COLUMNS = self.root['columns']
        LINES = self.root['lines']

        return len(contents) == LINES and all(len(line) == COLUMNS for line in contents)