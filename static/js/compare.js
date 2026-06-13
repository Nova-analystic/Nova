(function () {
    var c1Input = document.getElementById("c1-input");
    var c2Input = document.getElementById("c2-input");
    var compareBtn = document.getElementById("compare-btn");
    var compareSpinner = document.getElementById("compare-spinner");
    var compareError = document.getElementById("compare-error");
    var compareResults = document.getElementById("compare-results");
    var profile1 = document.getElementById("profile-1");
    var profile2 = document.getElementById("profile-2");
    var compareTable = document.getElementById("compare-table");

    var params = new URLSearchParams(window.location.search);
    if (params.get("c1")) c1Input.value = params.get("c1");
    if (params.get("c2")) c2Input.value = params.get("c2");

    function showError(msg) {
        compareError.textContent = msg;
        compareError.style.display = "block";
        compareSpinner.style.display = "none";
        compareResults.style.display = "none";
    }

    function escHtml(str) {
        if (!str) return "";
        return String(str)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;");
    }

    function fetchChannel(id) {
        return fetch("/api/channel-data/" + encodeURIComponent(id))
            .then(function (r) {
                if (!r.ok) throw new Error("Channel not found: " + id);
                return r.json();
            });
    }

    function renderProfile(el, ch) {
        var thumbHtml = ch.thumbnail
            ? "<img src='" + ch.thumbnail + "' alt='" + escHtml(ch.title) + "' class='cmp-thumb' />"
            : "<div class='cmp-thumb-placeholder'>" + escHtml(ch.title.charAt(0)) + "</div>";

        el.innerHTML =
            thumbHtml +
            "<div>" +
            "<div class='cmp-name'>" + escHtml(ch.title) + "</div>" +
            "<div class='cmp-category'>" + escHtml(ch.category) + " &bull; " + escHtml(ch.country) + "</div>" +
            "</div>";
    }

    function bigger(a, b) {
        return a >= b ? "cmp-winner" : "";
    }

    function renderTable(ch1, ch2) {
        var rows = [
            ["Subscribers", ch1.subscribers, ch2.subscribers, ch1.subscribers_raw, ch2.subscribers_raw],
            ["Total Views", ch1.total_views, ch2.total_views, ch1.total_views_raw, ch2.total_views_raw],
            ["Total Videos", ch1.video_count, ch2.video_count, ch1.video_count_raw, ch2.video_count_raw],
            ["Est. Monthly Views", ch1.monthly_views, ch2.monthly_views, 0, 0],
            ["Monthly Earnings (Low)", ch1.monthly_earnings_low, ch2.monthly_earnings_low, 0, 0],
            ["Monthly Earnings (High)", ch1.monthly_earnings_high, ch2.monthly_earnings_high, 0, 0],
            ["Yearly Earnings", ch1.yearly_earnings, ch2.yearly_earnings, 0, 0],
            ["RPM", ch1.rpm, ch2.rpm, ch1.rpm_raw, ch2.rpm_raw],
            ["Category", ch1.category, ch2.category, null, null],
            ["Country", ch1.country, ch2.country, null, null],
            ["Rank Badge", ch1.rank_badge, ch2.rank_badge, null, null],
            ["Growth Rate", "+" + ch1.growth_rate + "%", "+" + ch2.growth_rate + "%", ch1.growth_rate, ch2.growth_rate]
        ];

        var html = "<thead><tr>" +
            "<th>Metric</th>" +
            "<th>" + escHtml(ch1.title) + "</th>" +
            "<th>" + escHtml(ch2.title) + "</th>" +
            "</tr></thead><tbody>";

        rows.forEach(function (row) {
            var label = row[0];
            var v1 = row[1];
            var v2 = row[2];
            var raw1 = row[3];
            var raw2 = row[4];
            var cls1 = "";
            var cls2 = "";

            if (raw1 !== null && raw1 !== 0 && raw2 !== null && raw2 !== 0) {
                if (raw1 > raw2) { cls1 = "cmp-winner"; }
                else if (raw2 > raw1) { cls2 = "cmp-winner"; }
            }

            html +=
                "<tr>" +
                "<td class='cmp-label-col'>" + escHtml(label) + "</td>" +
                "<td class='" + cls1 + "'>" + escHtml(String(v1)) + "</td>" +
                "<td class='" + cls2 + "'>" + escHtml(String(v2)) + "</td>" +
                "</tr>";
        });

        html += "</tbody>";
        compareTable.innerHTML = html;
    }

    compareBtn.addEventListener("click", function () {
        var id1 = c1Input.value.trim();
        var id2 = c2Input.value.trim();

        if (!id1 || !id2) {
            showError("Please enter both Channel IDs.");
            return;
        }

        compareError.style.display = "none";
        compareResults.style.display = "none";
        compareSpinner.style.display = "flex";

        Promise.all([fetchChannel(id1), fetchChannel(id2)])
            .then(function (results) {
                var ch1 = results[0];
                var ch2 = results[1];

                if (ch1.error) { showError("Channel 1: " + ch1.error); return; }
                if (ch2.error) { showError("Channel 2: " + ch2.error); return; }

                compareSpinner.style.display = "none";
                renderProfile(profile1, ch1);
                renderProfile(profile2, ch2);
                renderTable(ch1, ch2);
                compareResults.style.display = "block";
            })
            .catch(function (err) {
                showError("Error: " + err.message);
            });
    });

    if (c1Input.value && c2Input.value) {
        compareBtn.click();
    }
})();