# Demo script (60 to 90 seconds)

Goal: show a recruiter the whole flow, from X-ray upload to a stored result and the next appointment.

## Before recording

1. Start the backend and the frontend (see the README, "Getting started").
2. Use a clean browser window at 1920x1080, zoom 100 percent, no bookmarks bar, no other tabs.
3. Prepare two test X-ray images from the dataset (one healthy, one TB) and fake patient data only. Never show real patient names or emails.
4. Record with Win+G (Xbox Game Bar), 1080p. Narrate in one language, or skip audio and add captions.

## Shot list

| # | Time | What to show | Say or caption |
|---|------|--------------|----------------|
| 1 | 0:00-0:05 | Welcome dashboard | "Decision-support tool for doctors, TB screening from chest X-rays" |
| 2 | 0:05-0:15 | New Analysis: fill name, age, symptoms, risk factors | "Patient data and clinical context are stored with the scan" |
| 3 | 0:15-0:25 | Upload the healthy X-ray, click Analyze Image | "ResNet18 with CLAHE and gamma preprocessing" |
| 4 | 0:25-0:35 | Result card: predicted class and probabilities | "Class plus the probability of each class" |
| 5 | 0:35-0:45 | Repeat quickly with the TB image | "TB is the hardest class: 0.85 recall in testing" |
| 6 | 0:45-0:55 | Saved analyses table: modify, delete | "Full record management" |
| 7 | 0:55-1:10 | Next Visit: book an appointment, then try a time 10 minutes from another visit | "The server refuses overlaps: 30 minutes apart, 09:00 to 18:00" |
| 8 | 1:10-1:20 | Dashboard statistics and charts | "Metrics and TB trend at a glance" |
| 9 | 1:20-1:30 | Terminal: `http://localhost:8000/docs` in the browser | "REST API documented automatically" |

## Where to put the file

- Under about 10 MB: drag it into the GitHub README editor, or commit it as `docs/demo/demo.mp4` (hard limit 100 MB per file in git).
- Larger: upload to YouTube as unlisted and paste the link in the README under "Demo".
- Optional: a 5 to 10 second GIF as `docs/demo/demo.gif` shown at the top of the README.

## Screenshots to replace

`docs/screenshots/app-patient-form.png`, `app-analysis-result.png` and `app-saved-analyses.png` come from the report and show an older layout. Replace them with captures of the current interface, keeping the same file names so the README needs no edits.
