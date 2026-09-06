# 🎯 Madsta – Instagram OSINT Tool

> Extract usernames and HIDDEN mentions from Instagram stories, highlights, and profiles

<img width="663" height="281" alt="image" src="https://github.com/user-attachments/assets/b7ee9967-d226-47be-a2ea-876ea59545ab" />

---

## 📌 What is Madsta?

Madsta is a lightweight Instagram OSINT tool that automates the extraction of HIDDEN usernames from public Instagram content. It is built for researchers, cybersecurity professionals, and OSINT enthusiasts.

**How it works:**
- Opens Chrome with anti‑detection settings
- You log in to Instagram manually (once)
- Visits target pages and grabs the page source
- Extracts usernames using multiple parsing methods
- Displays results in a colour‑coded terminal

**What it can find:**
- 🔍 **Active Stories** – who viewed or is mentioned
- 📊 **Highlights** – usernames in story highlights
- 👤 **Profiles** – tagged users and bio mentions
- 📄 **Raw Source** – direct HTML analysis

---

## 🚀 Quick Start

### 1. Clone & Install
```bash
git clone https://github.com/arinchatterg/madsta.git
cd madsta
pip install -r requirements.txt
```

### 2. Run
```bash
python madsta.py -u targetusername
```

### 3. Install globally (optional)
```bash
pip install -e .
madsta -u targetusername
```

---

## 🖥️ Menu & Screenshot

```text
======================================================================
  TARGET: @targetusername
  STATUS: Logged In
======================================================================
  [1] Scan Active Stories
  [2] Scan Highlights
  [3] Scan Target Profile (Source Page)
  [4] Scan Raw Story Source (View Source)
  [5] Change Target Username
  [6] Login to Instagram
  [7] Exit Tool
======================================================================
```

---

## 📊 Example Output

```text
[+] Extraction Complete. Found 8 Username(s):
----------------------------------------------------------------------
  [1] @johndoe      -> https://www.instagram.com/johndoe/
  [2] @janedoe      -> https://www.instagram.com/janedoe/
  [3] @friend1      -> https://www.instagram.com/friend1/
  [4] @friend2      -> https://www.instagram.com/friend2/
  [5] @user1        -> https://www.instagram.com/user1/
  [6] @user2        -> https://www.instagram.com/user2/
  [7] @user3        -> https://www.instagram.com/user3/
  [8] @user4        -> https://www.instagram.com/user4/
----------------------------------------------------------------------
```

---

## 🔧 Features
- **Multiple extraction methods** – JSON, HTML links, meta tags, @mentions, story viewers
- **Clean terminal output** – colour‑coded, with direct links
- **Browser automation** – anti‑detection, manual login, session persistence
- **Graceful error handling** – retries, clear messages

---

## 📦 Dependencies
- `selenium` >= 4.15.0
- `beautifulsoup4` >= 4.12.0
- `lxml` >= 4.9.0
- `requests` >= 2.31.0 (optional)

---

## 🛠️ Troubleshooting

**ChromeDriver not found**
- Download from chromedriver.chromium.org and place it in your PATH or the project folder.

**Login loop / stuck on login**
- Log in manually in Chrome first
- Disable 2FA temporarily or use an app‑specific password
- Clear cookies and try again

**No usernames found**
- The account may be private
- No public mentions exist
- The story/highlight is empty
- You might be rate‑limited – wait a few minutes

---

## ⚠️ Disclaimer
> This tool is for educational and research purposes only.  
> Always respect Instagram's Terms of Service. Do not use for harassment, stalking, or any malicious activity. The author is not responsible for misuse.

---

## 📝 License
MIT License – see the [LICENSE](LICENSE) file.

---

## 👨‍💻 Author
**@arinchatterg**  
[GitHub](https://github.com/arinchatterg) 

---

*Made with ❤️ and ☕ for the OSINT community*
