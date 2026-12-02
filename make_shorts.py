import argparse
import os
from moviepy import (
    AudioFileClip,
    ImageClip,
    TextClip,
    CompositeVideoClip,
    VideoFileClip,
    concatenate_videoclips,
)

WIDTH, HEIGHT = 1080, 1920
FPS = 30
DEFAULT_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

SCENES = [
    {
        "file": "scene1.mp4",
        "duration": 4.0,
        "text": "SCENE 1",
    },
    {
        "file": "scene2.mp4",
        "duration": 4.0,
        "text": "SCENE 2",
    },
]


def fit_vertical(clip, width=WIDTH, height=HEIGHT):
    scale = max(width / clip.w, height / clip.h)
    resized = clip.resized(scale)
    return resized.cropped(
        x_center=resized.w / 2,
        y_center=resized.h / 2,
        width=width,
        height=height,
    )


def build_short(output_path: str, audio_path: str | None = None):
    clips = []
    for item in SCENES:
        path = item["file"]
        if not os.path.exists(path):
            raise FileNotFoundError(f"Missing media file: {path}")

        ext = os.path.splitext(path)[1].lower()
        if ext in {".mp4", ".mov", ".mkv", ".webm"}:
            clip = VideoFileClip(path)
        else:
            clip = ImageClip(path).with_duration(item.get("duration", 4.0))

        clip = fit_vertical(clip)

        caption = item.get("text")
        if caption:
            font = DEFAULT_FONT if os.path.exists(DEFAULT_FONT) else None
            txt = (
                TextClip(
                    text=caption,
                    font=font,
                    font_size=68,
                    color="white",
                    stroke_color="black",
                    stroke_width=4,
                    method="caption",
                    size=(WIDTH - 120, None),
                )
                .with_position(("center", HEIGHT * 0.72))
                .with_duration(clip.duration)
            )
            clip = CompositeVideoClip([clip, txt])

        clips.append(clip)

    final = concatenate_videoclips(clips, method="compose")

    if audio_path and os.path.exists(audio_path):
        audio = AudioFileClip(audio_path).subclipped(0, final.duration)
        final = final.with_audio(audio)

    final.write_videofile(
        output_path,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        threads=4,
    )


def main():
    parser = argparse.ArgumentParser(description="Build 9:16 vertical short video")
    parser.add_argument("-o", "--output", default="final_short.mp4", help="Output MP4 path")
    parser.add_argument("-a", "--audio", default=None, help="Optional audio file path")
    args = parser.parse_args()
    build_short(args.output, args.audio)


if __name__ == "__main__":
    main()
