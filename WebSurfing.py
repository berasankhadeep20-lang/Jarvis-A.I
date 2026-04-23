import time
import urllib.parse as urlsearch
import webbrowser as wb

from SpeechVoiceRecog import SpeechVoiceRecognition

_SEARCH_SITES = frozenset({
    "google", "youtube", "wikipedia", "reddit", "amazon",
    "imdb", "twitter", "x", "stackoverflow", "facebook", "bbc", "maps",
})
_MESSAGE_SITES = frozenset({"gmail", "whatsapp"})


class WebSurfing:
    def __init__(self, gui):
        self.assistant = SpeechVoiceRecognition(gui)
        self.gui = gui

    def open_website(self):
        ans = "yes"
        while ans == "yes":
            self.assistant.speak("Enter the site name:")
            site = self.assistant.takevoicecommand().lower().replace(" ", "")

            url: str | None = None

            if site in _SEARCH_SITES:
                self.assistant.speak("Would you like to search something here? Say yes or no.")
                cond = self.assistant.takevoicecommand().lower()
                if cond == "yes":
                    url = self._open_search_website(site)
                else:
                    url = self._base_url(site)

            elif site in _MESSAGE_SITES:
                self.assistant.speak("Would you like to compose a message? Say yes or no.")
                cond = self.assistant.takevoicecommand().lower()
                if cond == "yes":
                    url = self._open_message_website(site)
                else:
                    url = f"https://www.{site}.com/"

            else:
                url = self._open_other_websites(site)

            if url:
                self.gui.write(f"Opening: {url}", tag="system")
                time.sleep(0.5)
                wb.open(url)
                self.assistant.speak("Site has been opened.")
            else:
                self.assistant.speak("Could not build a URL. Please try again.")

            self.assistant.speak("Would you like to open another site? Say yes or no.")
            ans = self.assistant.takevoicecommand().lower()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _base_url(site: str) -> str:
        """Return the home URL for a known site."""
        special = {
            "wikipedia": "https://en.wikipedia.org/",    # BUG FIX: was www.en.wikipedia.org
            "bbc": "https://www.bbc.co.uk/",
            "stackoverflow": "https://stackoverflow.com/",
            "maps": "https://maps.google.com/",
            "x": "https://www.x.com/",
            "twitter": "https://www.twitter.com/",
        }
        return special.get(site, f"https://www.{site}.com/")

    def _open_search_website(self, site: str) -> str | None:
        """Build search URL for a known site."""
        prompts = {
            "google": "Enter your Google search query:",
            "youtube": "Enter the video or topic to search on YouTube:",
            "wikipedia": "Enter the topic to look up on Wikipedia:",
            "reddit": "Enter a subreddit name or search topic:",
            "amazon": "Enter the product to search on Amazon:",
            "imdb": "Enter a movie, show, or celebrity for IMDb:",
            "twitter": "Enter a hashtag or username to search on Twitter/X:",
            "x": "Enter a hashtag or username to search on X:",
            "stackoverflow": "Enter a programming question for Stack Overflow:",
            "facebook": "Enter a profile name or page to open on Facebook:",
            "bbc": "Enter a news topic to search on BBC:",
            "maps": "Enter a location to find on Google Maps:",
        }
        search_urls = {
            "google": "https://www.google.com/search?q={}",
            "youtube": "https://www.youtube.com/results?search_query={}",
            "wikipedia": "https://en.wikipedia.org/w/index.php?search={}",
            "reddit": "https://www.reddit.com/search?q={}",
            "amazon": "https://www.amazon.com/s?k={}",
            "imdb": "https://www.imdb.com/find?q={}",
            "twitter": "https://twitter.com/search?q={}",
            "x": "https://x.com/search?q={}",
            "stackoverflow": "https://stackoverflow.com/search?q={}",
            "facebook": "https://www.facebook.com/{}",
            "bbc": "https://www.bbc.co.uk/search?q={}",
            "maps": "https://www.google.com/maps/search/?api=1&query={}",
        }

        prompt = prompts.get(site)
        template = search_urls.get(site)

        if not prompt or not template:
            self.assistant.speak(f"Search not supported for {site}.")
            return self._base_url(site)

        self.assistant.speak(prompt)
        query = self.assistant.takevoicecommand()
        return template.format(urlsearch.quote(query))

    def _open_message_website(self, site: str) -> str:
        if site == "gmail":
            self.assistant.speak("Enter the recipient's email address:")
            recipient = self.assistant.taketextcommand()
            self.assistant.speak("Enter the subject (or press Enter to skip):")
            subject = self.assistant.taketextcommand()
            self.assistant.speak("Enter the message body (or press Enter to skip):")
            body = self.assistant.taketextcommand()
            return (
                "https://mail.google.com/mail/?view=cm&fs=1"
                f"&to={urlsearch.quote(recipient)}"
                f"&su={urlsearch.quote(subject)}"
                f"&body={urlsearch.quote(body)}"
            )

        # WhatsApp
        self.assistant.speak("Enter the phone number with country code (e.g. 919876543210):")
        phonenum = self.assistant.taketextcommand()
        self.assistant.speak("Enter your message:")
        message = self.assistant.taketextcommand()
        return f"https://web.whatsapp.com/send?phone={phonenum}&text={urlsearch.quote(message)}"

    def _open_other_websites(self, site: str) -> str:
        self.assistant.speak(
            "Enter the top-level domain including the dot, for example .com or .org:"
        )
        tld = self.assistant.taketextcommand().strip()
        if not tld.startswith("."):
            tld = "." + tld

        self.assistant.speak("Enter the page path, or press Enter for the homepage:")
        page = self.assistant.taketextcommand().strip().lower().lstrip("/")

        if page:
            return f"https://www.{site}{tld}/{page}"
        return f"https://www.{site}{tld}/"
