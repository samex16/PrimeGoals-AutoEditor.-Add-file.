# PrimeGoals AutoEditor - Update

## التثبيت داخل GitHub Codespaces
```bash
sudo apt-get update && sudo apt-get install -y ffmpeg
pip install -r requirements.txt
```

## التشغيل
```bash
python main.py --input match.mp4
```

مع الشعار:
```bash
python main.py --input match.mp4 --logo primegoals.png
```

مع الشعار والموسيقى:
```bash
python main.py --input match.mp4 --logo primegoals.png --music music.mp3
```

النتائج في مجلد `output`.

مهم:
- البرنامج يقسم الفيديو حسب تغيّر المشاهد، ولا يكتشف الأهداف تلقائيًا.
- الموسيقى تستبدل صوت المباراة في هذا الإصدار.
- استخدم فيديوهات وموسيقى تملكها أو لديك إذن باستخدامها.
- يجب أن تكون صورة الشعار PNG وملف الموسيقى MP3 أو WAV.
