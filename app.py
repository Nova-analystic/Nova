from flask import Flask, render_template, request, jsonify
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import config
import random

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
    return config.RPM_BY_CATEGORY.get(category_name, config.RPM_BY_CATEGORY["default"])

def estimate_earnings(views, rpm):
    return (views / 1000) * rpm

def get_category_name(category_id):
    return config.CATEGORY_ID_MAP.get(str(category_id), "Entertainment")

def build_channel_data(channel_item):
    snippet = channel_item.get("snippet", {})
    stats = channel_item.get("statistics", {})
    branding = channel_item.get("brandingSettings", {}).get("channel", {})

    channel_id = channel_item.get("id", "")
    title = snippet.get("title", "Unknown Channel")
    description = snippet.get("description", "")
    country = snippet.get("country", "US")
    custom_url = snippet.get("customUrl", "")
    published_at = snippet.get("publishedAt", "")

    thumbnails = snippet.get("thumbnails", {})
    thumbnail_url = (
        thumbnails.get("high", {}).get("url") or
        thumbnails.get("medium", {}).get("url") or
        thumbnails.get("default", {}).get("url") or
        ""
    )

    subscribers = int(stats.get("subscriberCount", 0))
    total_views = int(stats.get("viewCount", 0))
    video_count = int(stats.get("videoCount", 0))
    hidden_subs = stats.get("hiddenSubscriberCount", False)

    topic_details = channel_item.get("topicDetails", {})
    topic_categories = topic_details.get("topicCategories", [])
    category = "Entertainment"
    if topic_categories:
        last = topic_categories[-1]
        category = last.split("/")[-1].replace("_", " ")

    rpm = get_rpm(category)
    monthly_views = int(total_views / max(1, 12))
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
            "views_raw": day_views,
            "rpm": f"${day_rpm:.2f}",
            "earnings": f"${day_earnings:,.0f}"
        })

    growth_rate = round(random.uniform(0.5, 5.5), 1)

    rank_badge = ""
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

    verified = subscribers >= 100_000

    return {
        "id": channel_id,
        "title": title,
        "description": description,
        "country": country,
        "custom_url": custom_url,
        "published_at": published_at[:10] if published_at else "",
        "thumbnail": thumbnail_url,
        "subscribers": format_number(subscribers),
        "subscribers_raw": subscribers,
        "total_views": format_number(total_views),
        "total_views_raw": total_views,
        "video_count": format_number(video_count),
        "video_count_raw": video_count,
        "hidden_subs": hidden_subs,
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
        "verified": verified,
        "branding_keywords": branding.get("keywords", "")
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
            if "snippet" in item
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
    except HttpError as e:
        return jsonify({"error": str(e), "suggestions": []}), 500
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
    except HttpError as e:
        return render_template("search.html", results=[], query=query, error=str(e))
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
    except HttpError as e:
        return render_template("channel.html", channel=None, error=str(e))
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
    except HttpError as e:
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)