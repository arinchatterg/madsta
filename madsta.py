#!/usr/bin/env python3
"""
Madsta - Instagram OSINT Tool
Extracts usernames and mentions from Instagram stories, highlights, and profiles.

Author: @arinchatterg
"""

import os
import sys
import time
import re
import platform
import argparse
from bs4 import BeautifulSoup
from urllib.parse import urlparse

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options as ChromeOptions
    from selenium.webdriver.chrome.service import Service
    from selenium.common.exceptions import WebDriverException, TimeoutException, NoSuchElementException
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.by import By
except ImportError:
    print("[ERROR] Selenium is not installed. Run: pip install selenium beautifulsoup4")
    sys.exit(1)


class Colors:
    """Just some colors for the terminal output."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    
    RED = "\033[91m"
    CYAN = "\033[96m"
    YELLOW = "\033[93m"
    GREEN = "\033[92m"
    WHITE = "\033[97m"
    DIM = "\033[2m"


def get_chrome_driver():
    """Sets up Chrome with some basic anti-detection stuff."""
    options = ChromeOptions()
    
    # Basic anti-detection flags
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--start-maximized")
    options.add_argument("--disable-infobars")
    options.add_argument("--disable-extensions")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    
    # Pretend to be a real browser
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    options.add_argument(f"user-agent={user_agent}")
    
    # Hide the fact that we're using automation
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    try:
        driver = webdriver.Chrome(options=options)
        
        # Remove the webdriver property from the page
        driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
            'source': '''
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5]
                });
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en']
                });
            '''
        })
        
        return driver
    except Exception as e:
        print(f"{Colors.RED}[ERROR]{Colors.WHITE} Failed to launch Chrome: {e}{Colors.RESET}")
        print(f"{Colors.YELLOW}[!]{Colors.WHITE} Make sure Chrome is installed and chromedriver is in PATH{Colors.RESET}")
        sys.exit(1)


class MadstaOSINT:
    def __init__(self, initial_target=""):
        self.current_target = initial_target.strip().lstrip('@') if initial_target else ""
        self.driver = None
        self.is_logged_in = False

    @staticmethod
    def clear_screen():
        os.system('cls' if os.name == 'nt' else 'clear')

    def render_header(self):
        self.clear_screen()
        self.print_banner()

    @staticmethod
    def print_banner():
        banner = f"""
{Colors.RED}  ███▄ ▄███▓ ▄▄▄     ▓█████▄   ██████ ▄▄▄█████▓ ▄▄▄     
{Colors.RED} ▓██▒▀█▀ ██▒▒████▄   ▒██▀ ██▌▒██    ▒ ▓  ██▒ ▓▒▒████▄   
{Colors.RED} ▓██    ▓██░▒██  ▀█▄ ░██   █▌░ ▓██▄   ▒ ▓██░ ▒░▒██  ▀█▄ 
{Colors.RED} ▒██    ▒██ ░██▄▄▄▄██░▓█▄   ▌  ▒   ██▒░ ▓██▓ ░ ░██▄▄▄▄██
{Colors.RED}▒▒██▒   ░██▒▒▓█   ▓██░▒████▓ ▒██████▒▒  ▒██▒ ░ ▒▓█   ▓██
{Colors.RED}░░ ▒░   ░  ░░▒▒   ▓▒█ ▒▒▓  ▒ ▒ ▒▓▒ ▒ ░  ▒ ░░   ░▒▒   ▓▒█
{Colors.RED}░░  ░      ░░ ░   ▒▒  ░ ▒  ▒ ░ ░▒  ░ ░    ░    ░ ░   ▒▒ 
{Colors.RED} ░      ░     ░   ▒   ░ ░  ░ ░  ░  ░    ░        ░   ▒  
{Colors.RED}░       ░         ░     ░          ░                 ░  
{Colors.CYAN}========================================================================
{Colors.BOLD} Madsta v4.0.0 {Colors.RESET}{Colors.CYAN}|{Colors.WHITE} Instagram Story, Highlight & Profile OSINT
{Colors.YELLOW} Developed by @arinchatterg
{Colors.CYAN}========================================================================{Colors.RESET}
"""
        print(banner)

    def setup_driver(self):
        """Starts up Chrome."""
        print(f"{Colors.CYAN}[*]{Colors.WHITE} Launching Chrome browser...{Colors.RESET}")
        self.driver = get_chrome_driver()
        print(f"{Colors.GREEN}[+]{Colors.WHITE} Chrome launched successfully.{Colors.RESET}")
        time.sleep(1)

    @staticmethod
    def extract_usernames(html_content, exclude_user=None):
        """Tries to find usernames in the page source using various methods."""
        soup = BeautifulSoup(html_content, 'html.parser')
        found_usernames = set()

        # Look in script tags for JSON data
        scripts = soup.find_all('script')
        for script in scripts:
            if script.string:
                patterns = [
                    r'"username"\s*:\s*"([^"]+)"',
                    r'@"username":"([^"]+)"',
                    r'"username":"([^"]+)"',
                    r'"owner":{"username":"([^"]+)"}',
                    r'"user":{"username":"([^"]+)"}',
                    r'"mention":{"username":"([^"]+)"',
                ]
                
                for pattern in patterns:
                    matches = re.findall(pattern, script.string)
                    for match in matches:
                        if match and match != exclude_user and len(match) > 1:
                            if not match.isdigit() and not match.startswith('http'):
                                found_usernames.add(match)

        # Check all links for Instagram profiles
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            matches = re.findall(r'instagram\.com/([a-zA-Z0-9_.]+)', href)
            for match in matches:
                if match not in ['stories', 'p', 'reel', 'explore', 'accounts', 'developer', 'highlights', 'direct', 'support', 'about', 'blog']:
                    if match != exclude_user and len(match) > 1:
                        found_usernames.add(match)

        # Look in meta tags
        meta_tags = soup.find_all(['meta', 'link'], attrs={'content': True})
        for tag in meta_tags:
            content = tag.get('content', '')
            matches = re.findall(r'instagram\.com/(?:stories/)?(?:highlights/)?([a-zA-Z0-9_.]+?)(?:/|$|\?)', content)
            for match in matches:
                if match not in ['stories', 'p', 'reel', 'explore', 'accounts', 'developer', 'highlights']:
                    if match != exclude_user and len(match) > 1:
                        found_usernames.add(match)

        # Grab @mentions from the text
        text_content = soup.get_text()
        mentions = re.findall(r'@([a-zA-Z0-9_.]+)', text_content)
        for match in mentions:
            if match != exclude_user and len(match) > 1 and not match.isdigit():
                found_usernames.add(match)

        # Story viewer URLs often contain usernames
        viewer_patterns = [
            r'story_viewer[^"]+instagram\.com/([a-zA-Z0-9_.]+)',
            r'ig_mention[^>]+href="[^"]*instagram\.com/([a-zA-Z0-9_.]+)',
        ]
        
        for pattern in viewer_patterns:
            matches = re.findall(pattern, html_content)
            for match in matches:
                if match != exclude_user and len(match) > 1:
                    found_usernames.add(match)

        # Filter out common non-username strings
        blacklist = {
            'instagram', 'null', 'undefined', '', 'default', 'share_to_story', 'self',
            'accounts', 'explore', 'developer', 'support', 'about', 'blog', 'careers',
            'privacy', 'terms', 'contact', 'jobs', 'press', 'security', 'verification'
        }
        
        filtered_results = []
        for u in found_usernames:
            if u.lower() not in blacklist and not u.isdigit() and len(u) > 1:
                if re.match(r'^[a-zA-Z0-9_.]+$', u):
                    filtered_results.append(u)
        
        return sorted(list(set(filtered_results)))

    def get_page_source(self, url, max_attempts=3):
        """Fetches the page source, retrying a few times if needed."""
        for attempt in range(max_attempts):
            try:
                self.driver.get(url)
                time.sleep(3)
                
                # Wait for the page to load
                try:
                    WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.TAG_NAME, "body"))
                    )
                except TimeoutException:
                    pass
                
                page_source = self.driver.page_source
                
                if page_source and len(page_source) > 1000:
                    return page_source
                else:
                    print(f"{Colors.YELLOW}[-]{Colors.WHITE} Attempt {attempt + 1}: Got minimal page source, retrying...{Colors.RESET}")
                    time.sleep(2)
                    
            except Exception as e:
                print(f"{Colors.YELLOW}[-]{Colors.WHITE} Attempt {attempt + 1} failed: {e}{Colors.RESET}")
                time.sleep(2)
        
        return None

    def handle_login(self):
        """Let the user log in manually through the browser."""
        if self.is_logged_in:
            return True

        self.render_header()
        print(f"{Colors.CYAN}{'=' * 70}")
        print(f"  {Colors.BOLD}INSTAGRAM LOGIN REQUIRED{Colors.RESET}")
        print(f"{Colors.CYAN}{'=' * 70}")
        
        print(f"\n{Colors.CYAN}[*]{Colors.WHITE} Navigating to Instagram...{Colors.RESET}")
        self.driver.get("https://www.instagram.com/")
        time.sleep(3)
        
        # Check if we're already logged in
        try:
            if "login" not in self.driver.current_url:
                print(f"{Colors.GREEN}[+]{Colors.WHITE} Already logged in!{Colors.RESET}")
                self.is_logged_in = True
                return True
        except:
            pass
        
        print(f"\n{Colors.YELLOW}[!]{Colors.WHITE} Please log in manually in the Chrome window.")
        print(f"{Colors.WHITE}    1. Enter your username/email")
        print(f"{Colors.WHITE}    2. Enter your password")
        print(f"{Colors.WHITE}    3. Click Login")
        print(f"{Colors.WHITE}    4. Wait for your feed to load")
        print(f"{Colors.CYAN}{'=' * 70}{Colors.RESET}\n")
        
        input(f"{Colors.GREEN}[>]{Colors.WHITE} Press ENTER when you have successfully logged in... {Colors.RESET}")
        
        # Double-check we're actually logged in
        if "login" in self.driver.current_url:
            print(f"{Colors.RED}[ERROR]{Colors.WHITE} Still on login page. Please try again.{Colors.RESET}")
            time.sleep(2)
            return False
        
        print(f"{Colors.GREEN}[+]{Colors.WHITE} Login successful!{Colors.RESET}")
        self.is_logged_in = True
        time.sleep(1)
        return True

    def scan_stories(self):
        """Grab usernames from someone's active stories."""
        self.render_header()
        print(f"{Colors.CYAN}[*]{Colors.WHITE} Scanning Active Stories for: {Colors.BOLD}@{self.current_target}{Colors.RESET}\n")
        
        story_url = f"https://www.instagram.com/stories/{self.current_target}/"
        page_source = self.get_page_source(story_url)
        
        if not page_source:
            print(f"{Colors.YELLOW}[-]{Colors.WHITE} Could not access story page. Account may be private or has no active stories.{Colors.RESET}")
            return
        
        # Check if the page exists
        if "Sorry, this page isn't available" in page_source or "Page Not Found" in page_source:
            print(f"{Colors.YELLOW}[-]{Colors.WHITE} No active stories found, or the account is private.{Colors.RESET}")
            return
        
        print(f"{Colors.CYAN}[*]{Colors.WHITE} Analyzing story source code...{Colors.RESET}")
        self._process_and_display(page_source, self.current_target, f"Active Stories for @{self.current_target}")

    def scan_highlights(self):
        """Check out someone's story highlights for usernames."""
        self.render_header()
        print(f"{Colors.YELLOW}[!]{Colors.WHITE} Enter username or paste direct highlight URL.")
        highlight_input = input(f"{Colors.GREEN}[>]{Colors.WHITE} (Press Enter to use @{self.current_target}): {Colors.RESET}").strip()
        if not highlight_input:
            highlight_input = self.current_target

        self.render_header()
        print(f"{Colors.CYAN}[*]{Colors.WHITE} Scanning Highlights for: {Colors.BOLD}{highlight_input}{Colors.RESET}\n")
        
        # Figure out if we got a URL or a username
        if highlight_input.startswith("http"):
            url = highlight_input
            parsed = urlparse(url)
            path_parts = parsed.path.strip('/').split('/')
            if path_parts and path_parts[0] not in ['stories', 'highlights']:
                username = path_parts[0]
            else:
                username = self.current_target
        else:
            username = highlight_input.strip().lstrip('@')
            url = f"https://www.instagram.com/{username}/"
        
        page_source = self.get_page_source(url)
        
        if not page_source:
            print(f"{Colors.YELLOW}[-]{Colors.WHITE} Could not access profile page.{Colors.RESET}")
            return
        
        if "Page Not Found" in page_source or "Sorry, this page isn't available" in page_source:
            print(f"{Colors.YELLOW}[-]{Colors.WHITE} Profile not found.{Colors.RESET}")
            return
        
        print(f"{Colors.CYAN}[*]{Colors.WHITE} Extracting metadata and mentions from source...{Colors.RESET}")
        self._process_and_display(page_source, username, f"Highlights for @{username}")

    def scan_profile_source(self):
        """Look through a profile page for tagged users and mentions."""
        self.render_header()
        print(f"{Colors.CYAN}[*]{Colors.WHITE} Scanning Profile Source Page for: {Colors.BOLD}@{self.current_target}{Colors.RESET}\n")
        
        profile_url = f"https://www.instagram.com/{self.current_target}/"
        page_source = self.get_page_source(profile_url)
        
        if not page_source:
            print(f"{Colors.YELLOW}[-]{Colors.WHITE} Could not access profile page.{Colors.RESET}")
            return
        
        if "Page Not Found" in page_source or "Sorry, this page isn't available" in page_source:
            print(f"{Colors.YELLOW}[-]{Colors.WHITE} Profile not found.{Colors.RESET}")
            return
        
        print(f"{Colors.CYAN}[*]{Colors.WHITE} Extracting profile data and mentions from source...{Colors.RESET}")
        self._process_and_display(page_source, self.current_target, f"Profile Source for @{self.current_target}")

    def scan_story_source_direct(self):
        """Get the raw HTML source of a story page."""
        self.render_header()
        print(f"{Colors.CYAN}[*]{Colors.WHITE} Fetching Story Source for: {Colors.BOLD}@{self.current_target}{Colors.RESET}\n")
        
        story_url = f"https://www.instagram.com/stories/{self.current_target}/"
        self.driver.get(f"view-source:{story_url}")
        time.sleep(3)
        
        page_source = self.driver.page_source
        
        if page_source and len(page_source) > 100:
            print(f"{Colors.CYAN}[*]{Colors.WHITE} Source code retrieved successfully. Analyzing...{Colors.RESET}")
            self._process_and_display(page_source, self.current_target, f"Raw Story Source for @{self.current_target}")
        else:
            print(f"{Colors.YELLOW}[-]{Colors.WHITE} Could not retrieve source code.{Colors.RESET}")

    def _process_and_display(self, html_content, exclude_user=None, context=""):
        """Show the extracted usernames in a nice format."""
        found_usernames = self.extract_usernames(html_content, exclude_user)
        
        if found_usernames:
            print(f"\n{Colors.GREEN}[+]{Colors.WHITE} Extraction Complete. Found {len(found_usernames)} Username(s):{Colors.RESET}")
            if context:
                print(f"{Colors.DIM}[*]{Colors.WHITE} Context: {context}{Colors.RESET}")
            print(f"{Colors.CYAN}{'-' * 70}{Colors.RESET}")
            
            for i, username in enumerate(found_usernames, 1):
                print(f"  {Colors.CYAN}[{i:2d}]{Colors.WHITE} @{username:<25} {Colors.DIM}-> https://www.instagram.com/{username}/{Colors.RESET}")
            
            print(f"{Colors.CYAN}{'-' * 70}{Colors.RESET}")
        else:
            print(f"\n{Colors.YELLOW}[-]{Colors.WHITE} No usernames extracted from the source.{Colors.RESET}")
            print(f"{Colors.DIM}[*]{Colors.WHITE} This could mean:")
            print(f"    1. No public mentions or tagged users exist in this content")
            print(f"    2. The account is private and we can't see the interactions")
            print(f"    3. The story/highlight doesn't contain any viewable mentions{Colors.RESET}")

    def pause_and_return(self):
        print(f"\n{Colors.GREEN}[>]{Colors.WHITE} Press ENTER to return to the main menu... {Colors.RESET}", end="")
        input()

    def main_loop(self):
        """The main menu loop."""
        while True:
            self.render_header()
            
            print(f"{Colors.CYAN}{'=' * 70}")
            print(f"  {Colors.BOLD}TARGET: {Colors.YELLOW}@{self.current_target if self.current_target else 'NOT SET'}{Colors.RESET}")
            print(f"  {Colors.BOLD}STATUS: {Colors.GREEN}{'Logged In' if self.is_logged_in else 'Not Logged In'}{Colors.RESET}")
            print(f"{Colors.CYAN}{'=' * 70}")
            print(f"  {Colors.CYAN}[1]{Colors.WHITE} Scan Active Stories")
            print(f"  {Colors.CYAN}[2]{Colors.WHITE} Scan Highlights")
            print(f"  {Colors.CYAN}[3]{Colors.WHITE} Scan Target Profile (Source Page)")
            print(f"  {Colors.CYAN}[4]{Colors.WHITE} Scan Raw Story Source (View Source)")
            print(f"  {Colors.CYAN}[5]{Colors.WHITE} Change Target Username")
            print(f"  {Colors.CYAN}[6]{Colors.WHITE} Login to Instagram")
            print(f"  {Colors.CYAN}[7]{Colors.WHITE} Exit Tool")
            print(f"{Colors.CYAN}{'=' * 70}")
            
            choice = input(f"\n{Colors.GREEN}[>]{Colors.WHITE} Select an option (1-7): {Colors.RESET}").strip()
            
            if choice in ['1', '2', '3', '4']:
                if not self.current_target:
                    print(f"{Colors.RED}[ERROR]{Colors.WHITE} No target set. Select [5] first.{Colors.RESET}")
                    time.sleep(2)
                    continue
                if not self.is_logged_in:
                    print(f"{Colors.RED}[ERROR]{Colors.WHITE} Not logged in. Select [6] first.{Colors.RESET}")
                    time.sleep(2)
                    continue

                if choice == '1':
                    self.scan_stories()
                elif choice == '2':
                    self.scan_highlights()
                elif choice == '3':
                    self.scan_profile_source()
                elif choice == '4':
                    self.scan_story_source_direct()
                    
                self.pause_and_return()
                
            elif choice == '5':
                self.render_header()
                new_target = input(f"{Colors.GREEN}[>]{Colors.WHITE} Enter new target username: {Colors.RESET}").strip().lstrip('@')
                if new_target:
                    self.current_target = new_target
                    print(f"{Colors.GREEN}[+]{Colors.WHITE} Target updated.{Colors.RESET}")
                    time.sleep(1.5)
                    
            elif choice == '6':
                self.handle_login()
                time.sleep(1)
                    
            elif choice == '7':
                self.render_header()
                print(f"{Colors.CYAN}[*]{Colors.WHITE} Exiting Madsta. Goodbye.{Colors.RESET}\n")
                break
                
            else:
                print(f"{Colors.RED}[ERROR]{Colors.WHITE} Invalid option.{Colors.RESET}")
                time.sleep(1.5)

    def run(self):
        """Kick off the whole thing."""
        self.clear_screen()
        self.print_banner()
        print(f"{Colors.CYAN}{'=' * 70}")
        print(f"  {Colors.BOLD}WELCOME TO MADSTA{Colors.RESET}")
        print(f"{Colors.CYAN}{'=' * 70}")
        
        print(f"\n{Colors.GREEN}[+]{Colors.WHITE} This tool will open Chrome for you to login to Instagram.")
        print(f"{Colors.GREEN}[+]{Colors.WHITE} Once logged in, you can scan stories, highlights, and profiles.")
        print(f"{Colors.CYAN}{'=' * 70}")
        
        input(f"\n{Colors.GREEN}[>]{Colors.WHITE} Press ENTER to launch Chrome and continue... {Colors.RESET}")
        
        # Start the browser
        self.setup_driver()
        
        # Handle login
        self.render_header()
        print(f"{Colors.CYAN}[*]{Colors.WHITE} Initial setup complete. Proceeding to login...{Colors.RESET}")
        time.sleep(1)
        
        if not self.handle_login():
            print(f"{Colors.RED}[ERROR]{Colors.WHITE} Login failed. Please restart the tool.{Colors.RESET}")
            self.driver.quit()
            sys.exit(1)
        
        # Get a target if we don't have one
        if not self.current_target:
            self.render_header()
            target_input = input(f"{Colors.GREEN}[>]{Colors.WHITE} Enter target username to analyze: {Colors.RESET}").strip().lstrip('@')
            if target_input:
                self.current_target = target_input
        
        try:
            self.main_loop()
        except KeyboardInterrupt:
            self.render_header()
            print(f"\n{Colors.YELLOW}[!]{Colors.WHITE} Operation cancelled.{Colors.RESET}\n")
        except Exception as e:
            self.render_header()
            print(f"\n{Colors.RED}[ERROR]{Colors.WHITE} Unexpected error: {e}{Colors.RESET}\n")
        finally:
            if self.driver:
                print(f"{Colors.CYAN}[*]{Colors.WHITE} Closing browser...{Colors.RESET}")
                time.sleep(1.5)
                try:
                    self.driver.quit()
                except:
                    pass


def main():
    parser = argparse.ArgumentParser(description="Madsta OSINT Tool by @arinchatterg")
    parser.add_argument('-u', '--username', type=str, help='Initial target username')
    args = parser.parse_args()
    
    if not sys.stdout.isatty():
        for attr in dir(Colors):
            if not attr.startswith('__'):
                setattr(Colors, attr, "")

    tool = MadstaOSINT(initial_target=args.username)
    tool.run()


if __name__ == "__main__":
    main()