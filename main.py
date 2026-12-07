import argparse
import subprocess
from pathlib import Path

from scenedetect import open_video, SceneManager
from scenedetect.detectors import ContentDetector


def run(cmd):
    print("\nتشغيل:", " ".join(map(str, cmd)))
    subprocess.run(cmd, check=True)


def main():
    parser = argparse.ArgumentParser(
        description="PrimeGoals AutoEditor - تقسيم المشاهد وتحويلها إلى فيديو عمودي"
    )
    parser.add_argument("--input", required=True, help="ملف المباراة MP4")
    parser.add_argument("--logo", help="صورة الشعار PNG")
    parser.add_argument("--music", help="ملف موسيقى مرخّص MP3 أو WAV")
    parser.add_argument("--threshold", type=float, default=27.0,
                        help="حساسية اكتشاف تغيّر المشاهد (الافتراضي 27)")
    parser.add_argument("--min-scene", type=float, default=2.0,
                        help="أقل مدة للمشهد بالثواني (الافتراضي 2)")
    parser.add_argument("--out", default="output", help="مجلد النتائج")
    args = parser.parse_args()

    source = Path(args.input)
    if not source.is_file():
        raise SystemExit(f"لم أجد ملف الفيديو: {source}")
    if args.logo and not Path(args.logo).is_file():
        raise SystemExit(f"لم أجد ملف الشعار: {args.logo}")
    if args.music and not Path(args.music).is_file():
        raise SystemExit(f"لم أجد ملف الموسيقى: {args.music}")

    output_dir = Path(args.out)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("جاري تحليل الفيديو واكتشاف تغيّر المشاهد...")
    video = open_video(str(source))
    manager = SceneManager()
    manager.add_detector(ContentDetector(
        threshold=args.threshold,
        min_scene_len=max(1, int(args.min_scene * video.frame_rate))
    ))
    manager.detect_scenes(video, show_progress=True)
    scenes = manager.get_scene_list()

    if not scenes:
        raise SystemExit("لم يتم اكتشاف مشاهد. جرّب خفض --threshold إلى 20.")

    print(f"تم اكتشاف {len(scenes)} مشهدًا.")
    for index, (start, end) in enumerate(scenes, start=1):
        start_sec = start.get_seconds()
        duration = end.get_seconds() - start_sec
        if duration <= 0:
            continue

        cmd = ["ffmpeg", "-y", "-ss", f"{start_sec:.3f}",
               "-i", str(source), "-t", f"{duration:.3f}"]

        logo_index = None
        music_index = None
        next_index = 1

        if args.logo:
            logo_index = next_index
            cmd += ["-i", args.logo]
            next_index += 1

        if args.music:
            music_index = next_index
            cmd += ["-stream_loop", "-1", "-i", args.music]
            next_index += 1

        filters = [
            "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,setsar=1[base]"
        ]
        video_label = "[base]"

        if logo_index is not None:
            filters.append(
                f"[{logo_index}:v]scale=190:-1[logo];"
                f"[base][logo]overlay=W-w-35:H-h-55[vout]"
            )
            video_label = "[vout]"

        cmd += ["-filter_complex", ";".join(filters),
                "-map", video_label]

        if music_index is not None:
            # الموسيقى المرخّصة تحل محل صوت المباراة في هذا الإصدار.
            cmd += ["-map", f"{music_index}:a:0"]
        else:
            cmd += ["-map", "0:a?"]

        target = output_dir / f"PrimeGoals_{index:03d}.mp4"
        cmd += [
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart", "-shortest", str(target)
        ]

        try:
            run(cmd)
            print(f"تم حفظ: {target}")
        except subprocess.CalledProcessError:
            print(f"تعذّر تصدير المشهد رقم {index}. تحقق من الملف والشعار/الموسيقى.")

    print(f"\nانتهى العمل. النتائج داخل المجلد: {output_dir.resolve()}")
    print("ملاحظة: البرنامج يكتشف تغيّر المشاهد، ولا يتعرّف تلقائيًا على الأهداف.")


if __name__ == "__main__":
    main()
