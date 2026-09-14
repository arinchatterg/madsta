# madsta

<img width="663" height="281" alt="image" src="https://github.com/user-attachments/assets/b7ee9967-d226-47be-a2ea-876ea59545ab" />

A small Python script I wrote to pull usernames out of Instagram stories,
highlights, and profile pages. It opens a real Chrome window via Selenium,
you log in yourself, and it scrapes the page source for `@mentions` and
links to `/username/` URLs.

Built it because I got tired of manually squinting at source dumps.

## What it does

Opens Chrome (undetected-ish, see notes below)
You log in to Instagram once, manually
Pick a target from the menu, it navigates there and dumps the source
Parses out usernames with BeautifulSoup
Prints them with direct links

It does NOT bypass login, crack private accounts, or do anything clever.
If the account is private, you get nothing.

## Setup

Needs Python 3.9+, Chrome, and chromedriver on your PATH (or in this folder).

    git clone https://github.com/arinchatterg/madsta.git
    cd madsta
    pip install -r requirements.txt

Then:

    python madsta.py -u someusername

## Menu

Once it's running you get a little prompt:

    1) Scan active stories
    2) Scan highlights
    3) Scan profile source
    4) Scan raw story source
    5) Change target
    6) Log in
    7) Quit

Option 1-2 only work if you're logged in and the account is public. Option 3
usually works even logged out, but you'll see less.

## Output

Something like:

    Found 8 usernames:

    @johndoe     https://instagram.com/johndoe
    @janedoe     https://instagram.com/janedoe
    ...

It dedupes and skips obvious junk (instagram's own accounts, login links,
etc.). If you get zero results and you know there should be some, you're
probably rate limited, wait a few minutes.

## Requirements

    selenium>=4.15
    beautifulsoup4>=4.12
    lxml>=4.9
    requests>=2.31

## Common problems

**chromedriver not found** download it from
https://chromedriver.chromium.org/ and either drop it next to `madsta.py`
or put it on your PATH. Make sure the version matches your Chrome.

**Stuck on login** log in manually in the Chrome window that opens. Don't
close it. Sometimes Instagram throws a captcha; solve it and it should
continue. If you have 2FA on, either disable it for testing or generate an
app password.

**Zero results** private account, empty story, rate limit, or Instagram
changed their HTML again. Check the `debug_source.html` file it writes on
failure and see what's actually in there.

**It used to work and now doesn't** Instagram changes things constantly.
Open an issue with the HTML structure you're seeing and I'll take a look
when I get time.

## Notes on detection

It uses a few common tweaks (disabling the automation flag, custom user
agent, etc.). This is NOT reliable. Instagram can and will flag accounts
that scrape too aggressively. Use a throwaway account if you're going to
run this a lot. Don't run it against your main.

## What this isn't

Not a follower scraper
Not a private account tool
Not a mass harvest tool
Not maintained as a product, it's a script I use occasionally

## License

MIT. Do whatever, don't blame me.

## Disclaimer

Scraping Instagram violates their ToS. This is for research/learning. If
you use it to harass people that's on you, not me.

## TODO

- [ ] Stop hardcoding the Chrome user-agent, read from a config
- [ ] Handle Instagram's "suspicious login" interstitial
- [ ] Maybe port to Playwright, Selenium is annoying
- [ ] Add a `--json` output flag
