from datetime import datetime

import pytz

from SpeechVoiceRecog import SpeechVoiceRecognition

# Complete timezone map — 195 UN-recognized countries
_TIMEZONES = {
    "afghanistan": "Asia/Kabul",
    "albania": "Europe/Tirane",
    "algeria": "Africa/Algiers",
    "andorra": "Europe/Andorra",
    "angola": "Africa/Luanda",
    "antigua and barbuda": "America/Antigua",
    "argentina": "America/Argentina/Buenos_Aires",
    "armenia": "Asia/Yerevan",
    "australia": "Australia/Sydney",
    "austria": "Europe/Vienna",
    "azerbaijan": "Asia/Baku",
    "bahamas": "America/Nassau",
    "bahrain": "Asia/Bahrain",
    "bangladesh": "Asia/Dhaka",
    "barbados": "America/Barbados",
    "belarus": "Europe/Minsk",
    "belgium": "Europe/Brussels",
    "belize": "America/Belize",
    "benin": "Africa/Porto-Novo",
    "bhutan": "Asia/Thimphu",
    "bolivia": "America/La_Paz",
    "bosnia and herzegovina": "Europe/Sarajevo",
    "botswana": "Africa/Gaborone",
    "brazil": "America/Sao_Paulo",
    "brunei": "Asia/Brunei",
    "bulgaria": "Europe/Sofia",
    "burkina faso": "Africa/Ouagadougou",
    "burundi": "Africa/Gitega",
    "cabo verde": "Atlantic/Cape_Verde",
    "cambodia": "Asia/Phnom_Penh",
    "cameroon": "Africa/Douala",
    "canada": "America/Toronto",
    "central african republic": "Africa/Bangui",
    "chad": "Africa/Ndjamena",
    "chile": "America/Santiago",
    "china": "Asia/Shanghai",
    "colombia": "America/Bogota",
    "comoros": "Indian/Comoro",
    "congo": "Africa/Brazzaville",
    "costa rica": "America/Costa_Rica",
    "croatia": "Europe/Zagreb",
    "cuba": "America/Havana",
    "cyprus": "Asia/Nicosia",
    "czech republic": "Europe/Prague",
    "czechia": "Europe/Prague",
    "democratic republic of the congo": "Africa/Kinshasa",
    "denmark": "Europe/Copenhagen",
    "djibouti": "Africa/Djibouti",
    "dominica": "America/Dominica",
    "dominican republic": "America/Santo_Domingo",
    "ecuador": "America/Guayaquil",
    "egypt": "Africa/Cairo",
    "el salvador": "America/El_Salvador",
    "equatorial guinea": "Africa/Malabo",
    "eritrea": "Africa/Asmara",
    "estonia": "Europe/Tallinn",
    "eswatini": "Africa/Mbabane",
    "ethiopia": "Africa/Addis_Ababa",
    "fiji": "Pacific/Fiji",
    "finland": "Europe/Helsinki",
    "france": "Europe/Paris",
    "gabon": "Africa/Libreville",
    "gambia": "Africa/Banjul",
    "georgia": "Asia/Tbilisi",
    "germany": "Europe/Berlin",
    "ghana": "Africa/Accra",
    "greece": "Europe/Athens",
    "grenada": "America/Grenada",
    "guatemala": "America/Guatemala",
    "guinea": "Africa/Conakry",
    "guinea-bissau": "Africa/Bissau",
    "guyana": "America/Guyana",
    "haiti": "America/Port-au-Prince",
    "honduras": "America/Tegucigalpa",
    "hungary": "Europe/Budapest",
    "iceland": "Atlantic/Reykjavik",
    "india": "Asia/Kolkata",
    "indonesia": "Asia/Jakarta",
    "iran": "Asia/Tehran",
    "iraq": "Asia/Baghdad",
    "ireland": "Europe/Dublin",
    "israel": "Asia/Jerusalem",
    "italy": "Europe/Rome",
    "ivory coast": "Africa/Abidjan",
    "jamaica": "America/Jamaica",
    "japan": "Asia/Tokyo",
    "jordan": "Asia/Amman",
    "kazakhstan": "Asia/Almaty",
    "kenya": "Africa/Nairobi",
    "kiribati": "Pacific/Tarawa",
    "korea north": "Asia/Pyongyang",
    "north korea": "Asia/Pyongyang",
    "korea south": "Asia/Seoul",
    "south korea": "Asia/Seoul",
    "kuwait": "Asia/Kuwait",
    "kyrgyzstan": "Asia/Bishkek",
    "laos": "Asia/Vientiane",
    "latvia": "Europe/Riga",
    "lebanon": "Asia/Beirut",
    "lesotho": "Africa/Maseru",
    "liberia": "Africa/Monrovia",
    "libya": "Africa/Tripoli",
    "liechtenstein": "Europe/Vaduz",
    "lithuania": "Europe/Vilnius",
    "luxembourg": "Europe/Luxembourg",
    "madagascar": "Indian/Antananarivo",
    "malawi": "Africa/Blantyre",
    "malaysia": "Asia/Kuala_Lumpur",
    "maldives": "Indian/Maldives",
    "mali": "Africa/Bamako",
    "malta": "Europe/Valletta",
    "marshall islands": "Pacific/Majuro",
    "mauritania": "Africa/Nouakchott",
    "mauritius": "Indian/Mauritius",
    "mexico": "America/Mexico_City",
    "micronesia": "Pacific/Chuuk",
    "moldova": "Europe/Chisinau",
    "monaco": "Europe/Monaco",
    "mongolia": "Asia/Ulaanbaatar",
    "montenegro": "Europe/Podgorica",
    "morocco": "Africa/Casablanca",
    "mozambique": "Africa/Maputo",
    "myanmar": "Asia/Yangon",
    "namibia": "Africa/Windhoek",
    "nauru": "Pacific/Nauru",
    "nepal": "Asia/Kathmandu",
    "netherlands": "Europe/Amsterdam",
    "new zealand": "Pacific/Auckland",
    "nicaragua": "America/Managua",
    "niger": "Africa/Niamey",
    "nigeria": "Africa/Lagos",
    "north macedonia": "Europe/Skopje",
    "norway": "Europe/Oslo",
    "oman": "Asia/Muscat",
    "pakistan": "Asia/Karachi",
    "palau": "Pacific/Palau",
    "panama": "America/Panama",
    "papua new guinea": "Pacific/Port_Moresby",
    "paraguay": "America/Asuncion",
    "peru": "America/Lima",
    "philippines": "Asia/Manila",
    "poland": "Europe/Warsaw",
    "portugal": "Europe/Lisbon",
    "qatar": "Asia/Qatar",
    "romania": "Europe/Bucharest",
    "russia": "Europe/Moscow",
    "rwanda": "Africa/Kigali",
    "saint kitts and nevis": "America/St_Kitts",
    "saint lucia": "America/St_Lucia",
    "saint vincent and the grenadines": "America/St_Vincent",
    "samoa": "Pacific/Apia",
    "san marino": "Europe/San_Marino",
    "sao tome and principe": "Africa/Sao_Tome",
    "saudi arabia": "Asia/Riyadh",
    "senegal": "Africa/Dakar",
    "serbia": "Europe/Belgrade",
    "seychelles": "Indian/Mahe",
    "sierra leone": "Africa/Freetown",
    "singapore": "Asia/Singapore",
    "slovakia": "Europe/Bratislava",
    "slovenia": "Europe/Ljubljana",
    "solomon islands": "Pacific/Guadalcanal",
    "somalia": "Africa/Mogadishu",
    "south africa": "Africa/Johannesburg",
    "south sudan": "Africa/Juba",
    "spain": "Europe/Madrid",
    "sri lanka": "Asia/Colombo",
    "sudan": "Africa/Khartoum",
    "suriname": "America/Paramaribo",
    "sweden": "Europe/Stockholm",
    "switzerland": "Europe/Zurich",
    "syria": "Asia/Damascus",
    "taiwan": "Asia/Taipei",
    "tajikistan": "Asia/Dushanbe",
    "tanzania": "Africa/Dar_es_Salaam",
    "thailand": "Asia/Bangkok",
    "timor-leste": "Asia/Dili",
    "togo": "Africa/Lome",
    "tonga": "Pacific/Tongatapu",
    "trinidad and tobago": "America/Port_of_Spain",
    "tunisia": "Africa/Tunis",
    "turkey": "Europe/Istanbul",
    "turkmenistan": "Asia/Ashgabat",
    "tuvalu": "Pacific/Funafuti",
    "uganda": "Africa/Kampala",
    "ukraine": "Europe/Kiev",
    "united arab emirates": "Asia/Dubai",
    "uae": "Asia/Dubai",
    "united kingdom": "Europe/London",
    "uk": "Europe/London",
    "united states": "America/New_York",
    "usa": "America/New_York",
    "us": "America/New_York",
    "uruguay": "America/Montevideo",
    "uzbekistan": "Asia/Tashkent",
    "vanuatu": "Pacific/Efate",
    "venezuela": "America/Caracas",
    "vietnam": "Asia/Ho_Chi_Minh",
    "yemen": "Asia/Aden",
    "zambia": "Africa/Lusaka",
    "zimbabwe": "Africa/Harare",
}


class DateTime:
    def __init__(self, gui):
        self.time_zones = _TIMEZONES
        self.assistant = SpeechVoiceRecognition(gui)
        self.gui = gui

    def get_time_date(self):
        ans = "yes"
        while ans == "yes":
            self.assistant.speak("Enter the country name:")
            country = self.assistant.takevoicecommand().lower().strip()

            if not country:
                self.assistant.speak("No country entered. Please try again.")
                continue

            timezone_name = self.time_zones.get(country)

            if timezone_name:
                try:
                    timezone = pytz.timezone(timezone_name)
                    country_time = datetime.now(timezone)
                    time_str = country_time.strftime("%A, %d %B %Y  |  %I:%M:%S %p %Z")
                    self.assistant.speak(f"The date and time in {country.title()} is: {time_str}.")
                except pytz.UnknownTimeZoneError:
                    self.assistant.speak(f"Timezone data error for '{country}'. Please report this bug.")
            else:
                # Fuzzy match — help with partial names
                suggestions = [c for c in self.time_zones if country in c or c in country]
                if suggestions:
                    self.assistant.speak(
                        f"Did you mean: {', '.join(s.title() for s in suggestions[:3])}? "
                        "Try again with the exact country name."
                    )
                else:
                    self.assistant.speak(
                        f"Sorry, I don't have timezone data for '{country}'. "
                        "Try the full country name (e.g., 'united states', 'south korea')."
                    )

            self.assistant.speak("Enter another country? Say yes or no.")
            ans = self.assistant.takevoicecommand().lower().strip()
