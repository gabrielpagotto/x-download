import os, time, pickle, asyncio
from dataclasses import dataclass
from http.cookiejar import Cookie, MozillaCookieJar
from typing import List
from selenium import webdriver
from selenium.webdriver.common.by import By
import yt_dlp


@dataclass
class Application:

    x_username: str

    __hrefs = []
    __driver = webdriver.Chrome()
    __caches_dir = os.path.join(os.getcwd(), "cache")
    __downloads_dir = os.path.join(os.getcwd(), "download", "media")

    def start(self):
        os.makedirs(self.__caches_dir, exist_ok=True)
        os.makedirs(self.__downloads_dir, exist_ok=True)
        self.__driver.get("https://x.com/i/flow/login")
        self.load_cached_cookies()

    def load_cached_cookies(self) -> None:
        if os.path.isfile("cookies.pkl"):
            cookies = pickle.load(open("cookies.pkl", "rb"))
            for cookie in cookies:
                self.__driver.add_cookie(cookie)

    def save_cookies_on_cache(self):
        pickle.dump(self.__driver.get_cookies(), open("cookies.pkl", "wb"))

    def wait_login(self) -> None:
        waiting = True
        while waiting:
            if not self.__driver.current_url.__contains__("/i/flow/login"):
                waiting = False
            else:
                time.sleep(0.5)

    def go_media(self):
        self.__driver.get(f"https://x.com/{self.x_username}/media")
        time.sleep(1)

    def load_hrefs(self) -> List[str]:
        last_height = self.__driver.execute_script("return document.body.scrollHeight")
        no_change_start_time = None
        while True:
            links = self.__driver.find_elements(
                By.XPATH, f"//a[contains(@href, '{self.x_username}/status/')]"
            )
            for link in links:
                href = link.get_attribute("href")
                if href.__contains__("video"):
                    href, _ = href.split("/video")
                elif href.__contains__("photo"):
                    href, _ = href.split("/photo")
                else:
                    continue

                if href not in self.__hrefs:
                    self.__hrefs.append(href)

            self.__driver.execute_script("window.scrollBy(0, 500);")
            time.sleep(0.5)
            new_height = self.__driver.execute_script(
                "return document.body.scrollHeight"
            )
            if new_height > last_height:
                last_height = new_height
                no_change_start_time = None
            else:
                if no_change_start_time is None:
                    no_change_start_time = time.time()
                elif time.time() - no_change_start_time >= 5:
                    break

    async def download_hrefs(self):

        cookie_jar = MozillaCookieJar()

        for cookie in self.__driver.get_cookies():
            cookie_jar.set_cookie(
                Cookie(
                    version=0,
                    name=cookie["name"],
                    value=cookie["value"],
                    port=None,
                    port_specified=False,
                    domain=cookie.get("domain", ""),
                    domain_specified=bool(cookie.get("domain", "")),
                    domain_initial_dot=cookie.get("domain", "").startswith("."),
                    path=cookie.get("path", "/"),
                    path_specified=bool(cookie.get("path", "")),
                    secure=cookie.get("secure", False),
                    expires=cookie.get("expiry", None),
                    discard=False,
                    comment=None,
                    comment_url=None,
                    rest={"HttpOnly": cookie.get("httpOnly", False)},
                    rfc2109=False,
                )
            )

        cookie_jar.save("cache/cookies.txt", ignore_discard=True)

        async def __execute_task(href):
            ydl_opts = {
                "cookiefile": "cache/cookies.txt",
                "outtmpl": f"{self.__downloads_dir}/{self.x_username}/%(id)s.%(ext)s",
            }

            # if href.__contains__("video"):
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download(href)

        tasks = [__execute_task(href) for href in self.__hrefs]
        await asyncio.gather(*tasks)


async def main():
    # app = Application(x_username="YourSmallDoll3")
    app = Application(x_username="Frosty_rosee")
    app.start()
    app.wait_login()
    app.go_media()
    app.load_hrefs()

    await app.download_hrefs()

    app.save_cookies_on_cache()


if __name__ == "__main__":
    asyncio.run(main())

# options = webdriver.ChromeOptions()
# # options.add_experimental_option(
# #     "prefs",
# #     {
# #         "download.default_directory": download_dir,
# #         "download.prompt_for_download": False,
# #         "download.directory_upgrade": True,
# #         "safebrowsing.enabled": True,
# #     },
# # )

# app = webdriver.Chrome()

# urls_filename = "urls.txt"


# def save_cookies():
#     pickle.dump(app.get_cookies(), open("cookies.pkl", "wb"))


# def load_cookies():
#     app.get("https://x.com")
#     cookies = pickle.load(open("cookies.pkl", "rb"))
#     for cookie in cookies:
#         app.add_cookie(cookie)


# def open_media_url():
#     app.get("https://x.com/yoursmalldoll3/media")
#     time.sleep(2)


# def load_full_infinity_scroll():
#     last_height = app.execute_script("return document.body.scrollHeight")
#     no_change_start_time = None
#     hrefs = []

#     while True:
#         links = app.find_elements(
#             By.XPATH, "//a[contains(@href, 'YourSmallDoll3/status/')]"
#         )
#         for link in links:
#             href = link.get_attribute("href")
#             if href not in hrefs:
#                 hrefs.append(href)

#         app.execute_script("window.scrollBy(0, 500);")
#         time.sleep(0.5)
#         new_height = app.execute_script("return document.body.scrollHeight")
#         if new_height > last_height:
#             last_height = new_height
#             no_change_start_time = None
#         else:
#             if no_change_start_time is None:
#                 no_change_start_time = time.time()
#             elif time.time() - no_change_start_time >= 20:
#                 break
#     return hrefs


# if __name__ == "__main__":
#     load_cookies()

#     if os.path.isfile(urls_filename):
#         with open(urls_filename, "r") as file:
#             hrefs = file.readlines()
#             file.close()
#     else:
#         open_media_url()
#         hrefs = load_full_infinity_scroll()
#         with open(urls_filename, "w") as file:
#             file.writelines([href + "\n" for href in hrefs])
#             file.close()

#     href = hrefs[2]
#     app.get(href)

#     is_video = href.__contains__("video")

#     if is_video:
#         ...

#     # save_cookies()
#     app.close()
