import os
import subprocess
import zipfile
import shutil
from bs4 import BeautifulSoup
import pdb

global linkdict
linkdict = {}

DIR_URL = "http://textfiles.com/directory.html"
URL = "http://archives.textfiles.com/"
directories = ["Computers", "Hack", "Programming", "Piracy", "Internet", "Phreak", "Viruses"]


def link_dict():
    if not os.path.exists("directory.html"):
        subprocess.run(["wget", DIR_URL])

    with open("directory.html", "r") as file:
        content = file.read()

    content = content.splitlines()
    for line in content:
        if "href" in line.lower():
            soup = BeautifulSoup(line, "html.parser")
            text = soup.get_text(strip=True)
            link = soup.find("a")["href"]
            zip_link = URL + link + ".zip"
            linkdict[text] = zip_link
    return linkdict


def check_zips(d=directories):
    return False
    if not os.path.exists("./zips"):
        return False

    def names():
        lowercase_dirs = [item.lower() for item in d]
        for item in os.listdir("./zips"):
            item = str(item).replace(".zip", "")
            if not item in lowercase_dirs:
                print(f"! File {item} not in downloaded zip dir")
                return False

    def count():
        return len(os.listdir("./zips")) == len(d)

    return count() or names()


def retrieve(directories=directories):
    if not os.path.exists("directory.html"):
        subprocess.run(["wget", DIR_URL])

    with open("directory.html", "r") as file:
        content = file.read()

    content = content.splitlines()
    for line in content:
        if "href" in line.lower():
            soup = BeautifulSoup(line, "html.parser")
            text = soup.get_text(strip=True)
            # link = soup.find("a")["href"]
            zip_link = linkdict.get(text)
            if text in directories:
                try:
                    subprocess.run(["wget", "-O", f"./zips/{text}.zip", zip_link])
                except Exception as e:
                    print(f"Failed to download {text}: {e}")


def safe_join(base, *paths):
    final = os.path.abspath(os.path.join(base, *paths))
    if not final.startswith(os.path.abspath(base)):
        raise Exception("Zip file contains unsafe path: " + final)
    return final


def extract_zip(zip_path, extract_path):
    with zipfile.ZipFile(zip_path, "r") as zf:
        # Detect top-level folder in zip
        all_names = [name for name in zf.namelist() if name.strip()]
        top_levels = {name.split("/")[0] for name in all_names}

        strip_prefix = None
        if len(top_levels) == 1:
            strip_prefix = list(top_levels)[0] + "/"

        for member in zf.infolist():
            member_name = member.filename

            if member_name.endswith("/"):
                continue

            if strip_prefix and member_name.startswith(strip_prefix):
                member_name = member_name[len(strip_prefix) :]

            target_path = safe_join(extract_path, member_name)

            is_dir = (
                member.is_dir()
                or member.filename.endswith("/")
                or (member.file_size == 0 and not os.path.splitext(member.filename)[1])
            )

            if is_dir:
                if os.path.isfile(target_path):
                    os.remove(target_path)
                os.makedirs(target_path, exist_ok=True)
                continue

            parent = os.path.dirname(target_path)
            if os.path.exists(parent) and not os.path.isdir(parent):
                os.remove(parent)
            os.makedirs(parent, exist_ok=True)
            if os.path.isdir(target_path):
                continue
            with zf.open(member) as source, open(target_path, "wb") as target:
                target.write(source.read())


def clean_up():
    dirs = os.listdir(".")
    for item in dirs:
        if item.endswith(".zip"):
            shutil.rmtree(item)
        if ".html" in item and item.split(".")[-1].isdigit():
            os.remove(item)

    if os.path.exists("index.html"):
        os.remove("index.html")


def mediate_downloads(zips, topics=directories):
    for item in topics:
        if item not in zips:
            print(f"Downloading missing zip for {item}...")
            link = URL + item + ".zip"
            try:
                subprocess.run(["wget", "-P", "./zips", link])
            except Exception as e:
                print(f"Failed to download {link}: {e}")


link_dict()

pdb.set_trace()
if check_zips():
    print("All zip files already downloaded.")
else:
    print("Downloading zip files...")
    # mediate_downloads(directories, os.listdir("./zips"))
    shutil.rmtree("./zips", ignore_errors=True)
    shutil.rmtree("./txts", ignore_errors=True)
    os.makedirs("./zips", exist_ok=True)
    os.makedirs("./txts", exist_ok=True)
    retrieve()

for item in os.listdir("./zips"):
    if item.endswith(".zip"):
        file_path = os.path.join("./zips", item)
        item = str(item).replace(".zip", "")
        extract_zip(file_path, os.path.join("txts", item))

clean_up()
