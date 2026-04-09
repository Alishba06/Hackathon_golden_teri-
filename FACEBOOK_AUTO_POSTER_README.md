# Facebook Auto Poster - Setup Guide

## 🚀 Quick Start

### Run Once (Test Mode)
```bash
cd "G:\ALISHBA VVC\governor house work\governor-house-quater-4-work\start-hackthons\hackathon_0_part_1\AI_Employee_Vault"
python scripts/fb_auto_poster.py --test
```

### Run Once (Actual Post)
```bash
python scripts/fb_auto_poster.py
```

### Run via Batch File
```bash
run_facebook_poster.bat
```

---

## 📋 Features

✅ **Automated Posting** - Posts automatically from a predefined content list  
✅ **Content Rotation** - Each run posts the next item in the list  
✅ **State Tracking** - Remembers which post was last published  
✅ **Error Handling** - Gracefully handles token expiry and permission issues  
✅ **Logging** - Logs all posts (success/failure) to `/Logs/` folder  
✅ **Loop Support** - Automatically restarts from beginning when content ends  

---

## 📁 Files Created

| File | Purpose |
|------|---------|
| `scripts/fb_auto_poster.py` | Main auto poster script |
| `scripts/facebook_posts_content.txt` | Your post content (edit this!) |
| `scripts/.fb_poster_state.json` | Tracks last posted item (auto-created) |
| `run_facebook_poster.bat` | Easy run script for Windows |
| `Logs/facebook_auto_YYYYMMDD.jsonl` | Daily activity logs |

---

## ⚙️ Schedule Automatic Posting

### Option 1: Windows Task Scheduler (Recommended)

1. **Open Task Scheduler**
   - Press `Win + R`
   - Type: `taskschd.msc`
   - Press Enter

2. **Create Basic Task**
   - Click "Create Basic Task" in right panel
   - Name: `Facebook Auto Poster`
   - Description: `Automatically post to Facebook page`

3. **Set Trigger**
   - Choose: **Daily** or **Weekly**
   - Set time: e.g., `9:00 AM` (when your computer is usually on)

4. **Set Action**
   - Action: **Start a program**
   - Program/script: `G:\ALISHBA VVC\governor house work\governor-house-quater-4-work\start-hackthons\hackathon_0_part_1\AI_Employee_Vault\run_facebook_poster.bat`
   - Start in: `G:\ALISHBA VVC\governor house work\governor-house-quater-4-work\start-hackthons\hackathon_0_part_1\AI_Employee_Vault`

5. **Finish**
   - Click Finish
   - Task is now scheduled!

### Option 2: Manual Scheduling

Run the script whenever you want to post:

```bash
# Daily at 9 AM (add to Windows Task Scheduler)
python scripts/fb_auto_poster.py
```

---

## 📝 Customize Your Posts

Edit the content file:

```
G:\ALISHBA VVC\governor house work\governor-house-quater-4-work\start-hackthons\hackathon_0_part_1\AI_Employee_Vault\scripts\facebook_posts_content.txt
```

**Format:**
- One post per line
- Empty lines are skipped
- Lines starting with `#` are comments
- Emojis work! 🎉

**Example:**
```
# Morning motivation posts
🌅 Good morning! Start your day with positivity!

💪 Monday motivation: You can do anything you set your mind to!

# Product promotions
🔥 Special offer! 50% off this week only!
```

---

## 🔧 Commands

| Command | Description |
|---------|-------------|
| `python scripts/fb_auto_poster.py` | Post next content |
| `python scripts/fb_auto_poster.py --test` | Test mode (no actual post) |
| `python scripts/fb_auto_poster.py --reset` | Reset to first post |
| `python scripts/fb_auto_poster.py --next` | Skip to next post |
| `run_facebook_poster.bat` | Run via batch file |

---

## 📊 View Logs

Logs are saved to:
```
G:\ALISHBA VVC\governor house work\governor-house-quater-4-work\start-hackthons\hackathon_0_part_1\AI_Employee_Vault\Logs\facebook_auto_YYYYMMDD.jsonl
```

Each entry includes:
- Timestamp
- Post content
- Facebook Post ID
- Status (published/failed)
- Error message (if failed)

---

## ⚠️ Troubleshooting

### Error 190: Token Expired
```
python scripts/get_page_token.py
```
Then update `.env` with the new token.

### Error 200: Permission Issue
Make sure your token has:
- `pages_manage_posts`
- `pages_read_engagement`

### No Posts Found
Edit `scripts/facebook_posts_content.txt` and add your post content.

### Script Won't Run
Make sure Python is installed:
```bash
python --version
```

---

## 🎯 Example Schedule

| Frequency | Time | Result |
|-----------|------|--------|
| Daily | 9:00 AM | 1 post per day (15 days of content) |
| Every 12 hours | 9 AM, 9 PM | 2 posts per day (7-8 days of content) |
| Weekly | Monday 9 AM | 1 post per week (15 weeks of content) |
| Weekdays only | 9:00 AM | 1 post per weekday (3 weeks of content) |

---

## ✅ First Run Checklist

- [ ] Facebook token is valid (run `python scripts/get_page_token.py` if needed)
- [ ] Content file has posts (`scripts/facebook_posts_content.txt`)
- [ ] Test run successful (`python scripts/fb_auto_poster.py --test`)
- [ ] First post published (`python scripts/fb_auto_poster.py`)
- [ ] Task Scheduler configured (for automation)

---

**Your Facebook page will now post automatically!** 🎉
