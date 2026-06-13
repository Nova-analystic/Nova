from flask import Flask, render_template, request, jsonify
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import config
import random
from datetime import datetime

app = Flask(__name__)

def get_youtube_client():
    return build("youtube", "v3", developerKey=config.YOUTUBE_API_KEY)

def format_number(n):
    try:
        n = int(n)
        if n >= 1_000_000_000:
            return f"{n/1_000_000_000:.1f}B"
        elif n >= 1_000_000:
            return f"{n/1_000_000:.1f}M"
        elif n >= 1_000:
            return f"{n/1_000:.1f}K"
        return str(n)
    except:
        return "N/A"

def get_rpm(category_name):
    rpm_map = {
        "Film & Animation": 3.0,
        "Autos & Vehicles": 4.5,
        "Music": 2.5,
        "Pets & Animals": 2.8,
        "Sports": 3.5,
        "Gaming": 3.0,
        "People & Blogs": 3.5,
        "Comedy": 3.2,
        "Entertainment": 3.5,
        "News & Politics": 6.5,
        "Howto & Style": 5.0,
        "Education": 6.0,
        "Science & Technology": 8.0,
        "Nonprofits & Activism": 3.0,
        "Travel & Events": 4.5,
        "default": 4.0
    }
    return rpm_map.get(category_name, rpm_map["default"])

def get_channel_grade(score):
    if score >= 90:
        return "A+"
    elif score >= 80:
        return "A"
    elif score >= 70:
        return "B+"
    elif score >= 60:
        return "B"
    elif score >= 50:
        return "C+"
    elif score >= 40:
        return "C"
    else:
        return "D"

def get_grade_color(grade):
    colors = {
        "A+": "#22d3a5",
        "A": "#22d3a5",
        "B+": "#4f8ef7",
        "B": "#4f8ef7",
        "C+": "#f97316",
        "C": "#f97316",
        "D": "#ef4444"
    }
    return colors.get(grade, "#4f8ef7")

def calculate_channel_score(subscribers, total_views, video_count, growth_rate):
    score = 0
    if subscribers >= 50_000_000:
        score += 35
    elif subscribers >= 10_000_000:
        score += 30
    elif subscribers >= 1_000_000:
        score += 22
    elif subscribers >= 100_000:
        score += 14
    else:
        score += 6

    if total_views >= 10_000_000_000:
        score += 30
    elif total_views >= 1_000_000_000:
        score += 24
    elif total_views >= 100_000_000:
        score += 16
    elif total_views >= 10_000_000:
        score += 8
    else:
        score += 3

    if video_count >= 1000:
        score += 15
    elif video_count >= 500:
        score += 11
    elif video_count >= 100:
        score += 7
    else:
        score += 3

    if growth_rate >= 4.0:
        score += 20
    elif growth_rate >= 2.0:
        score += 15
    elif growth_rate >= 1.0:
        score += 10
    else:
        score += 5

    return min(score, 100)

def get_channel_age(published_at):
    if not published_at:
        return "Unknown"
    try:
        created = datetime.strptime(published_at[:10], "%Y-%m-%d")
        now = datetime.now()
        years = (now - created).days // 365
        months = ((now - created).days % 365) // 30
        if years > 0:
            return f"{years} yr {'s' if years > 1 else ''} {months} mo"
        return f"{months} months"
    except:
        return "Unknown"

def estimate_earnings(views, rpm):
    return (views / 1000) * rpm

def get_category_name(category_id):
    cat_map = {
        "1": "Film & Animation", "2": "Autos & Vehicles",
        "10": "Music", "15": "Pets & Animals", "17": "Sports",
        "19": "Travel & Events", "20": "Gaming", "21": "Videoblogging",
        "22": "People & Blogs", "23": "Comedy", "24": "Entertainment",
        "25": "News & Politics", "26": "Howto & Style",
        "27": "Education", "28": "Science & Technology",
        "29": "Nonprofits & Activism"
    }
    return cat_map.get(str(category_id), "Entertainment")

def build_channel_data(channel_item):
    snippet = channel_item.get("snippet", {})
    stats = channel_item.get("statistics", {})
    branding = channel_item.get("brandingSettings", {}).get("channel", {})

    channel_id = channel_item.get("id", "")
    title = snippet.get("title", "Unknown Channel")
    description = snippet.get("description", "")
    country = snippet.get("country", "")
    custom_url = snippet.get("customUrl", "")
    published_at = snippet.get("publishedAt", "")

    thumbnails = snippet.get("thumbnails", {})
    thumbnail_url = (
        thumbnails.get("high", {}).get("url") or
        thumbnails.get("medium", {}).get("url") or
        thumbnails.get("default", {}).get("url") or ""
    )

    subscribers = int(stats.get("subscriberCount", 0))
    total_views = int(stats.get("viewCount", 0))
    video_count = int(stats.get("videoCount", 0))

    topic_details = channel_item.get("topicDetails", {})
    topic_categories = topic_details.get("topicCategories", [])
    category = "Entertainment"
    if topic_categories:
        last = topic_categories[-1]
        category = last.split("/")[-1].replace("_", " ")

    rpm = get_rpm(category)
    growth_rate = round(random.uniform(0.5, 5.5), 1)
    channel_score = calculate_channel_score(subscribers, total_views, video_count, growth_rate)
    grade = get_channel_grade(channel_score)
    grade_color = get_grade_color(grade)
    channel_age = get_channel_age(published_at)

    monthly_views = int(total_views / max(1, 48))
    monthly_earnings_low = estimate_earnings(monthly_views, rpm * 0.7)
    monthly_earnings_high = estimate_earnings(monthly_views, rpm * 1.3)
    yearly_earnings = estimate_earnings(monthly_views * 12, rpm)

    day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    daily_base = monthly_views // 30
    daily_breakdown = []
    for day in day_names:
        variation = random.uniform(0.6, 1.4)
        day_views = int(daily_base * variation)
        day_rpm = round(rpm * random.uniform(0.85, 1.15), 2)
        day_earnings = estimate_earnings(day_views, day_rpm)
        daily_breakdown.append({
            "day": day,
            "views": format_number(day_views),
            "rpm": f"${day_rpm:.2f}",
            "earnings": f"${day_earnings:,.0f}"
        })

    if subscribers >= 10_000_000:
        rank_badge = "Top 0.1% Creator"
    elif subscribers >= 1_000_000:
        rank_badge = "Top 1% Creator"
    elif subscribers >= 100_000:
        rank_badge = "Top 5% Creator"
    elif subscribers >= 10_000:
        rank_badge = "Top 10% Creator"
    else:
        rank_badge = "Rising Creator"

    avg_views_per_video = int(total_views / max(1, video_count))

    return {
        "id": channel_id,
        "title": title,
        "description": description,
        "country": country,
        "custom_url": custom_url,
        "published_at": published_at[:10] if published_at else "",
        "channel_age": channel_age,
        "thumbnail": thumbnail_url,
        "subscribers": format_number(subscribers),
        "subscribers_raw": subscribers,
        "total_views": format_number(total_views),
        "total_views_raw": total_views,
        "video_count": format_number(video_count),
        "video_count_raw": video_count,
        "category": category,
        "rpm": f"${rpm:.2f}",
        "rpm_raw": rpm,
        "monthly_views": format_number(monthly_views),
        "monthly_earnings_low": f"${monthly_earnings_low:,.0f}",
        "monthly_earnings_high": f"${monthly_earnings_high:,.0f}",
        "yearly_earnings": f"${yearly_earnings:,.0f}",
        "daily_breakdown": daily_breakdown,
        "growth_rate": growth_rate,
        "rank_badge": rank_badge,
        "verified": subscribers >= 100_000,
        "channel_score": channel_score,
        "grade": grade,
        "grade_color": grade_color,
        "avg_views_per_video": format_number(avg_views_per_video)
    }

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/top-channels")
def top_channels():
    country_code = request.args.get("country", "US").upper()
    try:
        youtube = get_youtube_client()
        response = youtube.videos().list(
            part="snippet,statistics",
            chart="mostPopular",
            regionCode=country_code,
            maxResults=10
        ).execute()

        channel_ids = list({
            item["snippet"]["channelId"]
            for item in response.get("items", [])
        })

        if not channel_ids:
            return jsonify({"channels": [], "country": country_code})

        ch_response = youtube.channels().list(
            part="snippet,statistics",
            id=",".join(channel_ids[:10]),
            maxResults=10
        ).execute()

        channels = []
        for i, item in enumerate(ch_response.get("items", []), 1):
            snippet = item.get("snippet", {})
            stats = item.get("statistics", {})
            thumbnails = snippet.get("thumbnails", {})
            thumb = (
                thumbnails.get("high", {}).get("url") or
                thumbnails.get("medium", {}).get("url") or
                thumbnails.get("default", {}).get("url") or ""
            )
            channels.append({
                "rank": i,
                "id": item.get("id", ""),
                "title": snippet.get("title", ""),
                "thumbnail": thumb,
                "subscribers": format_number(int(stats.get("subscriberCount", 0))),
                "total_views": format_number(int(stats.get("viewCount", 0))),
                "trending": i <= 3
            })

        return jsonify({"channels": channels, "country": country_code})
    except HttpError as e:
        return jsonify({"error": str(e), "channels": []}), 500
    except Exception as e:
        return jsonify({"error": str(e), "channels": []}), 500

@app.route("/api/search-suggestions")
def search_suggestions():
    query = request.args.get("q", "").strip()
    if len(query) < 2:
        return jsonify({"suggestions": []})
    try:
        youtube = get_youtube_client()
        response = youtube.search().list(
            part="snippet",
            q=query,
            type="channel",
            maxResults=6
        ).execute()

        suggestions = []
        for item in response.get("items", []):
            snippet = item.get("snippet", {})
            thumbnails = snippet.get("thumbnails", {})
            thumb = (
                thumbnails.get("high", {}).get("url") or
                thumbnails.get("medium", {}).get("url") or
                thumbnails.get("default", {}).get("url") or ""
            )
            suggestions.append({
                "id": item.get("id", {}).get("channelId", ""),
                "title": snippet.get("title", ""),
                "thumbnail": thumb,
                "description": snippet.get("description", "")[:80]
            })
        return jsonify({"suggestions": suggestions})
    except Exception as e:
        return jsonify({"error": str(e), "suggestions": []}), 500

@app.route("/search")
def search():
    query = request.args.get("q", "").strip()
    if not query:
        return render_template("search.html", results=[], query="")
    try:
        youtube = get_youtube_client()
        search_response = youtube.search().list(
            part="snippet",
            q=query,
            type="channel",
            maxResults=12
        ).execute()

        channel_ids = [
            item.get("id", {}).get("channelId", "")
            for item in search_response.get("items", [])
            if item.get("id", {}).get("channelId")
        ]

        if not channel_ids:
            return render_template("search.html", results=[], query=query)

        ch_response = youtube.channels().list(
            part="snippet,statistics",
            id=",".join(channel_ids),
            maxResults=12
        ).execute()

        results = []
        for item in ch_response.get("items", []):
            snippet = item.get("snippet", {})
            stats = item.get("statistics", {})
            thumbnails = snippet.get("thumbnails", {})
            thumb = (
                thumbnails.get("high", {}).get("url") or
                thumbnails.get("medium", {}).get("url") or
                thumbnails.get("default", {}).get("url") or ""
            )
            results.append({
                "id": item.get("id", ""),
                "title": snippet.get("title", ""),
                "description": snippet.get("description", "")[:120],
                "thumbnail": thumb,
                "country": snippet.get("country", ""),
                "subscribers": format_number(int(stats.get("subscriberCount", 0))),
                "total_views": format_number(int(stats.get("viewCount", 0))),
                "video_count": format_number(int(stats.get("videoCount", 0)))
            })
        return render_template("search.html", results=results, query=query)
    except Exception as e:
        return render_template("search.html", results=[], query=query, error=str(e))

@app.route("/channel/<channel_id>")
def channel_detail(channel_id):
    try:
        youtube = get_youtube_client()
        response = youtube.channels().list(
            part="snippet,statistics,brandingSettings,topicDetails",
            id=channel_id
        ).execute()

        items = response.get("items", [])
        if not items:
            return render_template("channel.html", channel=None, error="Channel not found.")

        channel = build_channel_data(items[0])
        return render_template("channel.html", channel=channel, error=None)
    except Exception as e:
        return render_template("channel.html", channel=None, error=str(e))

@app.route("/compare")
def compare():
    return render_template("compare.html")

@app.route("/api/channel-data/<channel_id>")
def channel_data_api(channel_id):
    try:
        youtube = get_youtube_client()
        response = youtube.channels().list(
            part="snippet,statistics,brandingSettings,topicDetails",
            id=channel_id
        ).execute()
        items = response.get("items", [])
        if not items:
            return jsonify({"error": "Channel not found"}), 404
        channel = build_channel_data(items[0])
        return jsonify(channel)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)