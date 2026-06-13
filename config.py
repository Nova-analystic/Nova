import os
from dotenv import load_dotenv

load_dotenv()

YOUTUBE_API_KEY = "AIzaSyABJdN4ckZ79N4AIlZWV5FN9XsRbHkvzp8"

RPM_BY_CATEGORY = {
    "Film & Animation": 3.0,
    "Autos & Vehicles": 4.0,
    "Music": 2.5,
    "Pets & Animals": 2.8,
    "Sports": 3.5,
    "Short Movies": 2.0,
    "Travel & Events": 4.5,
    "Gaming": 3.0,
    "Videoblogging": 3.0,
    "People & Blogs": 3.5,
    "Comedy": 3.0,
    "Entertainment": 3.5,
    "News & Politics": 6.0,
    "Howto & Style": 4.0,
    "Education": 5.0,
    "Science & Technology": 7.0,
    "Nonprofits & Activism": 3.0,
    "default": 4.0
}

CATEGORY_ID_MAP = {
    "1": "Film & Animation",
    "2": "Autos & Vehicles",
    "10": "Music",
    "15": "Pets & Animals",
    "17": "Sports",
    "18": "Short Movies",
    "19": "Travel & Events",
    "20": "Gaming",
    "21": "Videoblogging",
    "22": "People & Blogs",
    "23": "Comedy",
    "24": "Entertainment",
    "25": "News & Politics",
    "26": "Howto & Style",
    "27": "Education",
    "28": "Science & Technology",
    "29": "Nonprofits & Activism"
}