(function () {
    var searchInput = document.getElementById("search-input");
    var searchBtn = document.getElementById("search-btn");
    var suggestionsDropdown = document.getElementById("suggestions-dropdown");
    var channelsList = document.getElementById("channels-list");
    var countryNameEl = document.getElementById("country-name");
    var countryFlagEl = document.getElementById("country-flag");
    var topSpinner = document.getElementById("top-spinner");
    var topError = document.getElementById("top-channels-error");

    var suggestTimeout = null;
    var lastQuery = "";

    var countryFlags = {
        "US": "🇺🇸", "IN": "🇮🇳", "GB": "🇬🇧", "CA": "🇨🇦", "AU": "🇦🇺",
        "DE": "🇩🇪", "FR": "🇫🇷", "BR": "🇧🇷", "JP": "🇯🇵", "KR": "🇰🇷",
        "MX": "🇲🇽", "RU": "🇷🇺", "PH": "🇵🇭", "ID": "🇮🇩", "PK": "🇵🇰",
        "NG": "🇳🇬", "TR": "🇹🇷", "ES": "🇪🇸", "IT": "🇮🇹", "SA": "🇸🇦",
        "EG": "🇪🇬", "AR": "🇦🇷", "TH": "🇹🇭", "VN": "🇻🇳", "MY": "🇲🇾",
        "ZA": "🇿🇦", "CO": "🇨🇴", "NL": "🇳🇱", "SE": "🇸🇪", "NO": "🇳🇴"
    };

    var countryNames = {
        "US": "United States", "IN": "India", "GB": "United Kingdom",
        "CA": "Canada", "AU": "Australia", "DE": "Germany", "FR": "France",
        "BR": "Brazil", "JP": "Japan", "KR": "South Korea", "MX": "Mexico",
        "RU": "Russia", "PH": "Philippines", "ID": "Indonesia", "PK": "Pakistan",
        "NG": "Nigeria", "TR": "Turkey", "ES": "Spain", "IT": "Italy",
        "SA": "Saudi Arabia", "EG": "Egypt", "AR": "Argentina", "TH": "Thailand",
        "VN": "Vietnam", "MY": "Malaysia", "ZA": "South Africa", "CO": "Colombia",
        "NL": "Netherlands", "SE": "Sweden", "NO": "Norway"
    };

    function detectCountry(callback) {
        if (navigator.geolocation) {
            navigator.geolocation.getCurrentPosition(
                function (pos) {
                    fetch("https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=" +
                        pos.coords.latitude + "&longitude=" + pos.coords.longitude +
                        "&localityLanguage=en")
                        .then(function (r) { return r.json(); })
                        .then(function (data) {
                            callback(data.countryCode || "US");
                        })
                        .catch(function () { callback("US"); });
                },
                function () { callback("US"); },
                { timeout: 5000 }
            );
        } else {
            callback("US");
        }
    }

    function loadTopChannels(countryCode) {
        topSpinner.classList.add("active");
        topError.style.display = "none";
        channelsList.innerHTML = "";

        var flag = countryFlags[countryCode] || "";
        var name = countryNames[countryCode] || countryCode;
        countryFlagEl.textContent = flag;
        countryNameEl.textContent = name;

        fetch("/api/top-channels?country=" + encodeURIComponent(countryCode))
            .then(function (r) { return r.json(); })
            .then(function (data) {
                topSpinner.classList.remove("active");
                if (data.error) {
                    topError.textContent = "Could not load channels: " + data.error;
                    topError.style.display = "block";
                    return;
                }
                renderChannels(data.channels || []);
            })
            .catch(function (err) {
                topSpinner.classList.remove("active");
                topError.textContent = "Failed to load channels. Check your API key and network.";
                topError.style.display = "block";
            });
    }

    function renderChannels(channels) {
        channelsList.innerHTML = "";
        if (!channels.length) {
            channelsList.innerHTML = "<div style='padding:24px;text-align:center;color:var(--text-muted);'>No channels found.</div>";
            return;
        }
        channels.forEach(function (ch) {
            var row = document.createElement("a");
            row.href = "/channel/" + ch.id;
            row.className = "channel-row";

            var rankClass = ch.rank <= 3 ? "rank-num top3" : "rank-num";
            var thumbHtml = ch.thumbnail
                ? "<img src='" + ch.thumbnail + "' alt='" + escHtml(ch.title) + "' class='ch-thumb' />"
                : "<div class='ch-thumb-placeholder'>" + escHtml(ch.title.charAt(0)) + "</div>";
            var trendingHtml = ch.trending
                ? "<span class='trending-badge'>Trending</span>"
                : "";

            row.innerHTML =
                "<span class='" + rankClass + "'>" + ch.rank + "</span>" +
                "<div class='ch-info'>" + thumbHtml +
                "<span class='ch-name'>" + escHtml(ch.title) + trendingHtml + "</span></div>" +
                "<span class='ch-subs'>" + escHtml(ch.subscribers) + "</span>" +
                "<span class='ch-views'>" + escHtml(ch.total_views) + "</span>";

            channelsList.appendChild(row);
        });
    }

    function fetchSuggestions(query) {
        if (!query || query.length < 2) {
            hideSuggestions();
            return;
        }
        if (query === lastQuery) return;
        lastQuery = query;

        fetch("/api/search-suggestions?q=" + encodeURIComponent(query))
            .then(function (r) { return r.json(); })
            .then(function (data) {
                if (searchInput.value.trim() !== query) return;
                var suggestions = data.suggestions || [];
                if (!suggestions.length) { hideSuggestions(); return; }
                renderSuggestions(suggestions);
            })
            .catch(function () { hideSuggestions(); });
    }

    function renderSuggestions(suggestions) {
        suggestionsDropdown.innerHTML = "";
        suggestions.forEach(function (s) {
            var item = document.createElement("a");
            item.href = "/channel/" + s.id;
            item.className = "suggestion-item";

            var thumbHtml = s.thumbnail
                ? "<img src='" + s.thumbnail + "' alt='" + escHtml(s.title) + "' class='suggestion-thumb' />"
                : "<div class='suggestion-thumb-placeholder'>" + escHtml(s.title.charAt(0)) + "</div>";

            item.innerHTML =
                thumbHtml +
                "<div><div class='suggestion-name'>" + escHtml(s.title) + "</div>" +
                "<div class='suggestion-desc'>" + escHtml(s.description) + "</div></div>";

            suggestionsDropdown.appendChild(item);
        });
        suggestionsDropdown.classList.add("active");
    }

    function hideSuggestions() {
        suggestionsDropdown.classList.remove("active");
        suggestionsDropdown.innerHTML = "";
        lastQuery = "";
    }

    function doSearch() {
        var q = searchInput.value.trim();
        if (!q) return;
        window.location.href = "/search?q=" + encodeURIComponent(q);
    }

    function escHtml(str) {
        if (!str) return "";
        return String(str)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;");
    }

    searchInput.addEventListener("input", function () {
        var q = searchInput.value.trim();
        clearTimeout(suggestTimeout);
        if (q.length < 2) { hideSuggestions(); return; }
        suggestTimeout = setTimeout(function () { fetchSuggestions(q); }, 280);
    });

    searchInput.addEventListener("keydown", function (e) {
        if (e.key === "Enter") { hideSuggestions(); doSearch(); }
        if (e.key === "Escape") { hideSuggestions(); }
    });

    searchBtn.addEventListener("click", function () {
        hideSuggestions();
        doSearch();
    });

    document.addEventListener("click", function (e) {
        if (!document.getElementById("search-container").contains(e.target)) {
            hideSuggestions();
        }
    });

    detectCountry(function (code) {
        loadTopChannels(code);
    });
})();