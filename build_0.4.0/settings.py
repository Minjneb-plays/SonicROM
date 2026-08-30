import configparser
import os

INI_FILE = "SonicROM.ini"

config = configparser.ConfigParser()


def load_settings():
    if not os.path.exists(INI_FILE):

        config["General"] = {
            "FirstRun": "True",
            "ShowWelcome": "True"
        }

        config["Recent"] = {
            "ROM1": "",
            "ROM2": "",
            "ROM3": "",
            "ROM4": "",
            "ROM5": ""
        }

        save_settings()

    config.read(INI_FILE)


def save_settings():
    with open(INI_FILE, "w") as f:
        config.write(f)