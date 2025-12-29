import re

import pandas
import requests
from bs4 import BeautifulSoup

from automation.Base import Base


# なんJ PRIDE
class Rock(Base):
    def __init__(self) -> None:
        self.name = "なんJ PRIDE"
        self.path = "自動化/なんJ PRIDE"
        self.url = "http://blog.livedoor.jp/rock1963roll/"
        self.result = []
        df = pandas.read_csv("drive_info.csv")
        self.driver_id = df[df["name"] == self.name]["id"].iloc[0]

    def run(self):
        """Run the scraping automation for this site."""
        print(f"Scraping {self.name}")
        try:
            resp = requests.get(self.url, timeout=30)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, features="html.parser")
            recent_tag = soup.find("ul", attrs={"class": "recent-article-image"})
            if recent_tag is None:
                print(f"No recent articles found for {self.name}")
                return
            
            recent_link_list = [
                x.find("a")["href"] 
                for x in recent_tag.find_all("li")[:10]
                if x.find("a") and x.find("a").get("href")
            ]
        except (requests.RequestException, AttributeError) as e:
            print(f"Error fetching main page for {self.name}: {e}")
            return
        
        for _link in recent_link_list:
            result = {
                "title": "",
                "link": _link,
                "path": "",
                "comment": [],
                "img_link": [],
            }
            try:
                # Get all HTML
                resp = requests.get(_link, timeout=30)
                resp.raise_for_status()
                soup = BeautifulSoup(resp.text, features="html.parser")

                # Get article head HTML
                self.article_head = soup.find("div", attrs={"class": "article-header"})
                if self.article_head is None:
                    print(f"No article header found for {_link}")
                    continue

                # Get deployed time
                abbr_tag = self.article_head.find("abbr")
                if abbr_tag is None or not abbr_tag.get("title"):
                    print(f"No date found for {_link}")
                    continue
                
                self.date_time = abbr_tag["title"]

                # Check if it is new article
                if not self.check_interval(self.date_time):
                    continue

                self.date_time = "".join(re.findall(r"\d+", self.date_time))[:12]

                # Get title
                title_tag = self.article_head.find("h2")
                if title_tag is None:
                    print(f"No title found for {_link}")
                    continue
                
                title = title_tag.text.strip()
                result["title"] = title

                # Get save path
                self.article_head = " ".join(re.findall(r"\w+", title)).strip()
                self.article_path = f"{self.path}/{self.date_time}_{self.article_head}"
                result["path"] = self.article_path

                # Get article body HTML
                article_body = soup.find("div", attrs={"class": "article-body-inner"})
                if article_body is None:
                    print(f"No article body found for {_link}")
                    continue

                # Get image links
                self.img_link = [
                    x.get("src", "") 
                    for x in article_body.find_all("img")
                    if x.get("src")
                ]
                result["img_link"] = self.img_link

                # Get comment head and body
                self.comment_head_list = [
                    x.text.strip()
                    for x in article_body.find_all("div", attrs={"class": "t_h"})
                ]
                self.comment_body_list = [
                    " ".join(re.findall(r"\w+", x.text[:140]))
                    for x in article_body.find_all("div", attrs={"class": "t_b"})
                    if "http" not in x.text[:140] and x.text.strip()
                ]
                result["comment"] = self.comment_body_list
                self.result.append(result)
                
                # Save and process
                self.save_upload()
                self.run_premiere()
            except (requests.RequestException, AttributeError, KeyError, IndexError) as e:
                print(f"Error processing article {_link}: {e}")
                continue
