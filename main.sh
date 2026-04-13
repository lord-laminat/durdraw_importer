#!/bin/bash

# get command args
INPUT_FILE=$1

if [ -z "$INPUT_FILE" ]; then
  echo "Error: No output filename provided."
  exit 1
fi

if [ -d "$INPUT_FILE" ]; then
  echo "Error: '$INPUT_FILE' is a directory."
  exit 1
elif [ ! -f "$INPUT_FILE" ]; then
  echo "Error: File '$INPUT_FILE' not found."
  exit 1
fi


# declare output file properties (you can change them)
OUTPUT_FILE="result.dur"
TITLE="Imported animation"
FRAMERATE=12
SCALE=80

# temp directories
FRAMES_PNG_DIR="/tmp/durdraw_importer/frames-png"
FRAMES_ASCII_DIR="/tmp/durdraw_importer/frames-ascii"
OUTPUT_JSON_FILE="/tmp/durdraw_importer/import_result.json"

rm -rf /tmp/durdraw_importer/
mkdir -p $FRAMES_PNG_DIR $FRAMES_ASCII_DIR


echo "Info: converting .mp4 file into separate .png frames..."
ffmpeg \
  -i $INPUT_FILE \
  -vf "fps=$FRAMERATE,scale=$SCALE:-1,eq=contrast=2:brightness=0.05" $FRAMES_PNG_DIR/frame_%04d.png \
  -loglevel 16


echo "Info: converting .png files into ascii-art .txt files..."
for f in $FRAMES_PNG_DIR/*.png; do
  jp2a --width=$SCALE "$f" >$FRAMES_ASCII_DIR/$(basename "$f" .png).txt
done


echo "Info: building an durdraw file from ascii frames..."
python txt2json.py \
  --input-directory $FRAMES_ASCII_DIR \
  --output $OUTPUT_JSON_FILE \
  --title "$TITLE" \
  --framerate $FRAMERATE


echo "Info: zipping $OUTPUT_JSON_FILE into $OUTPUT_FILE..."
gzip -c $OUTPUT_JSON_FILE > $OUTPUT_FILE


echo ""
echo "$INPUT_FILE succsessfully converted into $OUTPUT_FILE!"