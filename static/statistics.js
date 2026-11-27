// statistics.js - draws the charts of the statistics page with Chart.js
// The numbers come from python (insights.py) inside <script id="stats-data">.
// Colors are read from the css variables, so the charts also change with the dark theme.
(function () {
  var data = JSON.parse(document.getElementById("stats-data").textContent);
  var charts = [];
  var palette = ["#6d45ee", "#f59e0b", "#10b981", "#ec4899", "#0ea5e9", "#f97316", "#14b8a6", "#8b5cf6"];

  function css(name) {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  }

  function setup() {
    Chart.defaults.font.family = "Poppins, system-ui, sans-serif";
    Chart.defaults.color = css("--muted");
    Chart.defaults.borderColor = css("--border");
    Chart.defaults.maintainAspectRatio = false;
  }

  function draw() {
    charts.forEach(function (c) { c.destroy(); });
    charts = [];
    setup();
    var grid = { color: css("--border") };

    charts.push(new Chart(document.getElementById("chartTop"), {
      type: "bar",
      data: { labels: data.top_rated.labels, datasets: [{ label: "Average rating", data: data.top_rated.data,
              backgroundColor: css("--btn"), borderRadius: 8, barThickness: 18 }] },
      options: { indexAxis: "y", plugins: { legend: { display: false } },
                 scales: { x: { min: 0, max: 5, grid: grid }, y: { grid: { display: false } } } }
    }));

    charts.push(new Chart(document.getElementById("chartTrend"), {
      type: "line",
      data: { labels: data.trend.labels, datasets: data.trend.series.map(function (s, i) {
        return { label: s.name, data: s.data, borderColor: palette[i % palette.length], backgroundColor: palette[i % palette.length],
                 tension: 0.35, spanGaps: true, pointRadius: 4, borderWidth: 3 };
      }) },
      options: { plugins: { legend: { position: "bottom", labels: { usePointStyle: true, boxWidth: 8 } } },
                 scales: { y: { min: 1, max: 5, grid: grid }, x: { grid: { display: false } } } }
    }));

    charts.push(new Chart(document.getElementById("chartCategory"), {
      type: "doughnut",
      data: { labels: data.categories.labels, datasets: [{ data: data.categories.data, backgroundColor: palette,
              borderColor: css("--surface"), borderWidth: 3 }] },
      options: { cutout: "62%", plugins: { legend: { position: "bottom", labels: { usePointStyle: true, boxWidth: 8 } } } }
    }));

    charts.push(new Chart(document.getElementById("chartStatus"), {
      type: "bar",
      data: { labels: data.statuses.labels, datasets: [{ label: "Applications", data: data.statuses.data,
              backgroundColor: palette, borderRadius: 8 }] },
      options: { plugins: { legend: { display: false } },
                 scales: { y: { beginAtZero: true, ticks: { precision: 0 }, grid: grid }, x: { grid: { display: false } } } }
    }));

    charts.push(new Chart(document.getElementById("chartCity"), {
      type: "bar",
      data: { labels: data.cities.labels, datasets: [{ label: "Jobs", data: data.cities.data,
              backgroundColor: css("--btn"), borderRadius: 8 }] },
      options: { plugins: { legend: { display: false } },
                 scales: { y: { beginAtZero: true, ticks: { precision: 0 }, grid: grid }, x: { grid: { display: false } } } }
    }));
  }

  draw();
  // draw again when the user switches between light and dark theme
  document.addEventListener("themechange", draw);
})();
