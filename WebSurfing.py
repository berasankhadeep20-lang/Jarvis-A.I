import time
import urllib.parse as urlsearch
import webbrowser as wb

from SpeechVoiceRecog import SpeechVoiceRecognition


class WebSurfing:
    def __init__(self, gui):
        self.search_sites = (
            "google",
            "youtube",
            "wikipedia",
            "reddit",
            "amazon",
            "imdb",
            "twitter",
            "x",
            "stackoverflow",
            "facebook",
            "bbc",
            "maps",
        )
        self.message_sites = ("gmail", "whatsapp")
        self.assistant = SpeechVoiceRecognition(gui)
        self.gui = gui

    def open_website(self):
        ans = "yes"
        while ans == "yes":
            self.assistant.speak("Enter site name: ")
            site = self.assistant.takevoicecommand().lower().replace(" ", "")

            if site in self.search_sites:
                self.assistant.speak("Search something here? (yes/no): ")
                cond = self.assistant.takevoicecommand().lower()
                if cond == "yes":
                    url = self.open_search_website(site)
                else:
                    if site == "wikipedia":
                        url = f"https://en.{site}.org/"
                    elif site == "bbc":
                        url = f"https://www.{site}.co.uk/"
                    else:
                        url = f"https://www.{site}.com/"
            elif site in self.message_sites:
                self.assistant.speak("Search something here? (yes/no): ")
                cond = self.assistant.takevoicecommand().lower()
                if cond == "yes":
                    url = self.open_message_website(site)
                else:
                    url = f"https://www.{site}.com/"
            else:
                url = self.open_other_websites(site)

            self.gui.write("Opening site...")
            time.sleep(1)
            wb.open(url)

            self.assistant.speak("Site has been opened.")
            self.assistant.speak("Open another site? (yes/no): ")
            ans = self.assistant.takevoicecommand().lower()

    def open_search_website(self, site):
        if site == "google":
            self.assistant.speak("Enter your Google search: ")
            query = self.assistant.takevoicecommand()
            return f"https://www.google.com/search?q={urlsearch.quote(query)}"
        if site == "youtube":
            self.assistant.speak("Enter a video to search on Youtube: ")
            query = self.assistant.takevoicecommand()
            return f"https://www.youtube.com/results?search_query={urlsearch.quote(query)}"
        if site == "wikipedia":
            self.assistant.speak("Enter a topic to search on Wikipedia: ")
            query = self.assistant.takevoicecommand()
            return f"https://en.wikipedia.org/w/index.php?search={urlsearch.quote(query)}"
        if site == "reddit":
            self.assistant.speak("Enter a subreddit or a topic to search on Reddit: ")
            query = self.assistant.takevoicecommand()
            return f"https://www.reddit.com/search?q={urlsearch.quote(query)}"
        if site == "amazon":
            self.assistant.speak("Enter a product name to search on Amazon: ")
            query = self.assistant.takevoicecommand()
            return f"https://www.amazon.com/s?k={urlsearch.quote(query)}"
        if site == "imdb":
            self.assistant.speak("Enter a movie, TV show, or celebrity to search on IMDb: ")
            query = self.assistant.takevoicecommand()
            return f"https://www.imdb.com/find?q={urlsearch.quote(query)}"
        if site in ("twitter", "x"):
            self.assistant.speak("Enter a hashtag or profile to search on Twitter/X: ")
            query = self.assistant.takevoicecommand()
            return f"https://twitter.com/search?q={urlsearch.quote(query)}"
        if site == "stackoverflow":
            self.assistant.speak("Enter a programming question or topic to search on Stack Overflow: ")
            query = self.assistant.takevoicecommand()
            return f"https://stackoverflow.com/search?q={urlsearch.quote(query)}"
        if site == "facebook":
            self.assistant.speak("Enter a profile name or ID: ")
            query = self.assistant.takevoicecommand()
            return f"https://www.facebook.com/{urlsearch.quote(query)}"
        if site == "bbc":
            self.assistant.speak("Enter news topic to search on BBC: ")
            query = self.assistant.takevoicecommand()
            return f"https://www.bbc.co.uk/search?q={urlsearch.quote(query)}"

        self.assistant.speak("Enter location to search on Google Maps: ")
        query = self.assistant.takevoicecommand()
        return f"https://www.google.com/maps/search/?api=1&query={urlsearch.quote(query)}"

    def open_message_website(self, site):
        if site == "gmail":
            self.assistant.speak("Enter the recipient's email address: ")
            recipient = self.assistant.taketextcommand()
            self.assistant.speak("Enter the subject (optional): ")
            subject = self.assistant.taketextcommand()
            self.assistant.speak("Enter the message body (optional): ")
            body = self.assistant.taketextcommand()
            return (
                "https://mail.google.com/mail/?view=cm&fs=1"
                f"&to={urlsearch.quote(recipient)}"
                f"&su={urlsearch.quote(subject)}"
                f"&body={urlsearch.quote(body)}"
            )

        self.assistant.speak("Enter the phone number (with country code): ")
        phonenum = self.assistant.taketextcommand()
        self.assistant.speak("Enter the message: ")
        message = self.assistant.taketextcommand()
        return f"https://web.whatsapp.com/send?phone={phonenum}&text={urlsearch.quote(message)}"

    def open_other_websites(self, site):
        self.assistant.speak("Enter page (optional, leave blank for homepage): ")
        page = self.assistant.taketextcommand()
        self.assistant.speak("Enter Top-Level Domain (along with the dot '.', example: .com, .org)")
        tld = self.assistant.taketextcommand()

        if page:
            return f"https://www.{site}{tld}/{page.lower()}"
        return f"https://www.{site}{tld}/"
