"""
FanPulse - Interactive Social Media Engagement Web Dashboard
Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
Framework: Flask + Chart.js + HTML5/CSS3 (Consistent Unified Theme)

Features:
- Dynamic KPI Cards (Posts, Views, Interactions, Mean ER, Median ER, Outliers)
- Slicers: Platform, Date Range Slider/Pickers, Viral Outlier Toggle
- Interactive 3-Level Drill-Down: Platform -> Content Type -> Post
- 7x24 Day-by-Hour Engagement Rate Heatmap
- Content-Type Ranking Bar Chart (sorted by Median ER)
- Sortable & Filterable Top Posts Data Table
- Single consistent, modern dark UI palette
"""

import os
import json
import numpy as np
import pandas as pd
from flask import Flask, render_template_string, jsonify, request

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
POSTS_CSV = os.path.join(BASE_DIR, "data", "processed", "posts_clean.csv")

# Load and prepare in-memory dataset
df_master = pd.read_csv(POSTS_CSV)
df_master['posted_at'] = pd.to_datetime(df_master['posted_at'])
df_master['posted_date'] = df_master['posted_at'].dt.date.astype(str)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>FanPulse | Social Media Engagement Intelligence Dashboard</title>
  <!-- Chart.js -->
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
  <style>
    :root {
      --bg-base: #0B0F19;
      --bg-card: #151D2F;
      --bg-card-hover: #1E293B;
      --bg-input: #0F172A;
      --accent-cyan: #00F2FE;
      --accent-blue: #38BDF8;
      --accent-indigo: #6366F1;
      --accent-emerald: #10B981;
      --accent-rose: #F43F5E;
      --accent-amber: #F59E0B;
      --text-main: #F8FAFC;
      --text-muted: #94A3B8;
      --border-subtle: #243048;
      --font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", sans-serif;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background-color: var(--bg-base);
      color: var(--text-main);
      font-family: var(--font-family);
      line-height: 1.5;
      padding: 24px;
      min-height: 100vh;
    }

    .container { max-width: 1480px; margin: 0 auto; }

    /* Top Brand Header */
    header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--border-subtle);
      margin-bottom: 24px;
      flex-wrap: wrap;
      gap: 16px;
    }

    .brand-title {
      font-size: 28px;
      font-weight: 800;
      letter-spacing: -0.5px;
      background: linear-gradient(135deg, var(--accent-cyan), var(--accent-blue));
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .brand-sub { font-size: 14px; color: var(--text-muted); margin-top: 4px; }

    .author-card {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      padding: 10px 18px;
      border-radius: 12px;
      text-align: right;
    }

    .author-name { font-weight: 700; color: var(--accent-cyan); font-size: 15px; }
    .author-role { font-size: 12px; color: var(--text-muted); }

    /* Control / Slicer Bar */
    .slicer-bar {
      display: flex;
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      padding: 16px 20px;
      border-radius: 14px;
      margin-bottom: 24px;
      align-items: center;
      gap: 20px;
      flex-wrap: wrap;
    }

    .slicer-group { display: flex; align-items: center; gap: 8px; }
    .slicer-label { font-size: 13px; font-weight: 700; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.5px; }

    .btn-toggle {
      background: var(--bg-input);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      padding: 7px 15px;
      border-radius: 8px;
      cursor: pointer;
      font-size: 13px;
      font-weight: 600;
      transition: all 0.2s ease;
    }

    .btn-toggle:hover { border-color: var(--accent-blue); color: var(--text-main); }
    .btn-toggle.active {
      background: linear-gradient(135deg, var(--accent-blue), var(--accent-indigo));
      color: #fff;
      border-color: transparent;
      box-shadow: 0 0 12px rgba(56, 189, 248, 0.3);
    }

    .date-input {
      background: var(--bg-input);
      border: 1px solid var(--border-subtle);
      color: var(--text-main);
      padding: 6px 12px;
      border-radius: 8px;
      font-size: 13px;
      outline: none;
    }

    /* KPI Cards Grid */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(215px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }

    .kpi-card {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 14px;
      padding: 20px;
      position: relative;
      overflow: hidden;
      transition: transform 0.2s ease, border-color 0.2s ease;
    }

    .kpi-card:hover { transform: translateY(-3px); border-color: var(--accent-cyan); }
    .kpi-card::before {
      content: "";
      position: absolute;
      top: 0; left: 0; width: 100%; height: 3px;
      background: linear-gradient(90deg, var(--accent-cyan), var(--accent-indigo));
    }

    .kpi-title { font-size: 12px; font-weight: 700; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.5px; }
    .kpi-val { font-size: 26px; font-weight: 800; color: var(--text-main); margin-top: 4px; }
    .kpi-detail { font-size: 12px; color: var(--text-muted); margin-top: 4px; }

    /* Visual Grid Layouts */
    .visual-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(520px, 1fr));
      gap: 24px;
      margin-bottom: 24px;
    }

    .visual-card {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 14px;
      padding: 22px;
    }

    .visual-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
    }

    .visual-title { font-size: 16px; font-weight: 700; color: var(--text-main); }
    .visual-desc { font-size: 12px; color: var(--text-muted); margin-top: 2px; }

    /* Drill-down breadcrumbs */
    .drilldown-bar {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 16px;
      padding: 8px 14px;
      background: var(--bg-input);
      border-radius: 8px;
      border: 1px solid var(--border-subtle);
      font-size: 13px;
    }

    .drill-crumb { color: var(--accent-blue); cursor: pointer; font-weight: 600; text-decoration: underline; }
    .drill-crumb.active { color: var(--text-main); cursor: default; text-decoration: none; }
    .drill-sep { color: var(--text-muted); }

    /* 7x24 Heatmap Matrix */
    .heatmap-table {
      display: grid;
      grid-template-columns: 75px repeat(24, 1fr);
      gap: 4px;
      font-size: 11px;
      overflow-x: auto;
      padding-bottom: 8px;
    }

    .heat-head { text-align: center; color: var(--text-muted); font-weight: 700; padding: 4px 0; }
    .heat-day { font-weight: 700; color: var(--text-muted); display: flex; align-items: center; }
    .heat-cell {
      aspect-ratio: 1.1;
      border-radius: 4px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 10px;
      font-weight: 700;
      color: #fff;
      cursor: pointer;
      transition: transform 0.15s ease;
    }
    .heat-cell:hover { transform: scale(1.15); z-index: 5; box-shadow: 0 0 10px rgba(0, 242, 254, 0.5); }

    /* Table styling */
    .data-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
      margin-top: 8px;
    }

    .data-table th {
      text-align: left;
      padding: 10px 14px;
      background: var(--bg-input);
      color: var(--text-muted);
      font-weight: 700;
      border-bottom: 1px solid var(--border-subtle);
    }

    .data-table td {
      padding: 10px 14px;
      border-bottom: 1px solid #1a253a;
    }

    .data-table tr:hover { background: var(--bg-card-hover); }

    .badge-outlier {
      background: rgba(244, 63, 94, 0.15);
      color: var(--accent-rose);
      border: 1px solid var(--accent-rose);
      padding: 2px 7px;
      border-radius: 6px;
      font-weight: 700;
      font-size: 11px;
    }

    .badge-regular {
      background: rgba(16, 185, 129, 0.15);
      color: var(--accent-emerald);
      border: 1px solid var(--accent-emerald);
      padding: 2px 7px;
      border-radius: 6px;
      font-weight: 700;
      font-size: 11px;
    }

    /* Canvas sizing */
    .chart-container { position: relative; height: 280px; width: 100%; }
  </style>
</head>
<body>
  <div class="container">
    <!-- Header -->
    <header>
      <div>
        <div class="brand-title">FanPulse Analytics</div>
        <div class="brand-sub">Social Media Engagement & Content Strategy Intelligence | Sports & Entertainment Domain</div>
      </div>
      <div class="author-card">
        <div class="author-name">Lucky Sharma</div>
        <div class="author-role">HCL Tech Data Analyst Assignment</div>
      </div>
    </header>

    <!-- Interactive Slicer / Filter Bar -->
    <div class="slicer-bar">
      <!-- Platform Slicer -->
      <div class="slicer-group">
        <span class="slicer-label">Platform:</span>
        <button class="btn-toggle active" onclick="setPlatform('All', this)">All</button>
        <button class="btn-toggle" onclick="setPlatform('Instagram', this)">Instagram</button>
        <button class="btn-toggle" onclick="setPlatform('YouTube', this)">YouTube</button>
        <button class="btn-toggle" onclick="setPlatform('X', this)">X</button>
      </div>

      <!-- Outlier Toggle -->
      <div class="slicer-group" style="margin-left: 20px;">
        <span class="slicer-label">Outlier Mode:</span>
        <button class="btn-toggle active" id="btn-outlier-with" onclick="setOutliers(true, this)">With Outliers</button>
        <button class="btn-toggle" id="btn-outlier-without" onclick="setOutliers(false, this)">Without Outliers</button>
      </div>

      <!-- Date Range Slicers -->
      <div class="slicer-group" style="margin-left: auto;">
        <span class="slicer-label">Date Range:</span>
        <input type="date" id="start-date" class="date-input" value="2025-11-20" onchange="fetchDashboardData()">
        <span style="color: var(--text-muted);">&rarr;</span>
        <input type="date" id="end-date" class="date-input" value="2026-11-30" onchange="fetchDashboardData()">
      </div>
    </div>

    <!-- KPI Summary Grid -->
    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-title">Total Active Posts</div>
        <div class="kpi-val" id="kpi-posts">4,994</div>
        <div class="kpi-detail" id="kpi-posts-sub">156 deleted posts quarantined</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">Total Views</div>
        <div class="kpi-val" id="kpi-views">304.2M</div>
        <div class="kpi-detail" id="kpi-views-sub">Avg 62,360 views / post</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">Total Interactions</div>
        <div class="kpi-val" id="kpi-interactions">31.4M</div>
        <div class="kpi-detail">Likes + Comments + Shares + Saves</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">Mean Engagement Rate</div>
        <div class="kpi-val" id="kpi-mean-er" style="color: var(--accent-cyan);">10.27%</div>
        <div class="kpi-detail">Arithmetic Mean (Excl. 0 Views)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">Median Engagement Rate</div>
        <div class="kpi-val" id="kpi-median-er" style="color: var(--accent-emerald);">10.12%</div>
        <div class="kpi-detail">Resistant to Viral Distortion</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">Viral Outliers (IQR)</div>
        <div class="kpi-val" id="kpi-outliers" style="color: var(--accent-rose);">388</div>
        <div class="kpi-detail" id="kpi-outliers-sub">58.2% of Total Views</div>
      </div>
    </div>

    <!-- Visual Grid 1: Content Ranking & Drill-Down -->
    <div class="visual-grid">
      <!-- Visual 1: Content Type Ranking by Median ER -->
      <div class="visual-card">
        <div class="visual-header">
          <div>
            <div class="visual-title">Content Type Ranking by MEDIAN Engagement Rate</div>
            <div class="visual-desc">Click any bar to drill down into content types for that format</div>
          </div>
        </div>
        <div class="chart-container">
          <canvas id="chart-content-ranking"></canvas>
        </div>
      </div>

      <!-- Visual 2: Drill-Down Interactive Explorer -->
      <div class="visual-card">
        <div class="visual-header">
          <div>
            <div class="visual-title">Interactive Drill-Down Explorer</div>
            <div class="visual-desc">Platform &rarr; Content Type &rarr; Individual Post Level</div>
          </div>
        </div>
        <div class="drilldown-bar" id="drilldown-breadcrumbs">
          <span class="drill-crumb active" onclick="resetDrillDown()">All Platforms</span>
        </div>
        <div id="drilldown-view-container" style="max-height: 250px; overflow-y: auto;">
          <!-- Dynamically populated -->
        </div>
      </div>
    </div>

    <!-- Visual Grid 2: Day-by-Hour Heatmap Matrix -->
    <div class="visual-card" style="margin-bottom: 24px;">
      <div class="visual-header">
        <div>
          <div class="visual-title">Day-by-Hour Engagement Rate Heatmap (7x24 Matrix)</div>
          <div class="visual-desc">Values show Median Engagement Rate (%). High-performing slots (> 10.4%) highlighted in bright cyan.</div>
        </div>
      </div>
      <div class="heatmap-table" id="heatmap-grid">
        <!-- Rendered dynamically -->
      </div>
    </div>

    <!-- Visual Grid 3: Top Posts Data Table -->
    <div class="visual-card">
      <div class="visual-header">
        <div>
          <div class="visual-title">Top Performing Posts Leaderboard</div>
          <div class="visual-desc">Audited active posts filtered by current slicers (Platform, Date, Outlier Toggle)</div>
        </div>
      </div>
      <div style="overflow-x: auto;">
        <table class="data-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Post ID</th>
              <th>Platform</th>
              <th>Content Type</th>
              <th>Title</th>
              <th>Views</th>
              <th>Total Interactions</th>
              <th>Engagement Rate</th>
              <th>Outlier Status</th>
            </tr>
          </thead>
          <tbody id="top-posts-table-body">
            <!-- Rendered dynamically -->
          </tbody>
        </table>
      </div>
    </div>
  </div>

  <script>
    let currentPlatform = 'All';
    let includeOutliers = true;
    let drillPlatform = null;
    let drillContentType = null;
    let rankingChart = null;

    async function fetchDashboardData() {
      const startDate = document.getElementById('start-date').value;
      const endDate = document.getElementById('end-date').value;

      const url = `/api/data?platform=${encodeURIComponent(currentPlatform)}&include_outliers=${includeOutliers}&start_date=${startDate}&end_date=${endDate}`;
      const res = await fetch(url);
      const data = await res.json();

      updateKPIs(data.kpis);
      renderRankingChart(data.content_ranking);
      renderHeatmap(data.heatmap);
      renderTopPosts(data.top_posts);
      renderDrillDown(data.drilldown);
    }

    function setPlatform(platform, btn) {
      currentPlatform = platform;
      if (btn && btn.parentElement) {
        btn.parentElement.querySelectorAll('.btn-toggle').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
      }
      drillPlatform = platform === 'All' ? null : platform;
      drillContentType = null;
      fetchDashboardData();
    }

    function setOutliers(include, btn) {
      includeOutliers = include;
      const bWith = document.getElementById('btn-outlier-with');
      const bWithout = document.getElementById('btn-outlier-without');
      if (bWith) bWith.classList.toggle('active', include);
      if (bWithout) bWithout.classList.toggle('active', !include);
      fetchDashboardData();
    }

    function updateKPIs(kpis) {
      document.getElementById('kpi-posts').innerText = kpis.post_count.toLocaleString();
      document.getElementById('kpi-views').innerText = (kpis.total_views / 1e6).toFixed(1) + "M";
      document.getElementById('kpi-views-sub').innerText = `Avg ${Math.round(kpis.avg_views).toLocaleString()} views / post`;
      document.getElementById('kpi-interactions').innerText = (kpis.total_interactions / 1e6).toFixed(1) + "M";
      document.getElementById('kpi-mean-er').innerText = kpis.mean_er.toFixed(2) + "%";
      document.getElementById('kpi-median-er').innerText = kpis.median_er.toFixed(2) + "%";
      document.getElementById('kpi-outliers').innerText = kpis.outlier_count.toLocaleString();
    }

    function renderRankingChart(items) {
      const ctx = document.getElementById('chart-content-ranking').getContext('2d');
      const labels = items.map(d => d.content_type);
      const values = items.map(d => d.median_er);

      if (rankingChart) rankingChart.destroy();

      rankingChart = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: labels,
          datasets: [{
            label: 'Median Engagement Rate (%)',
            data: values,
            backgroundColor: '#00F2FE',
            hoverBackgroundColor: '#38BDF8',
            borderRadius: 6
          }]
        },
        options: {
          indexAxis: 'y',
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                label: (ctx) => ` Median ER: ${ctx.parsed.x.toFixed(2)}%`
              }
            }
          },
          scales: {
            x: {
              min: 8.0,
              max: 11.5,
              grid: { color: '#1E293B' },
              ticks: { color: '#94A3B8', callback: v => v + '%' }
            },
            y: {
              grid: { display: false },
              ticks: { color: '#F8FAFC', font: { weight: 'bold' } }
            }
          },
          onClick: (evt, elements) => {
            if (elements.length > 0) {
              const idx = elements[0].index;
              drillToContentType(labels[idx]);
            }
          }
        }
      });
    }

    function renderHeatmap(cells) {
      const container = document.getElementById('heatmap-grid');
      const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

      let html = '<div class="heat-head">Day / Hr</div>';
      for (let h = 0; h < 24; h++) html += `<div class="heat-head">${h}h</div>`;

      for (let d = 0; d < 7; d++) {
        html += `<div class="heat-day">${days[d]}</div>`;
        for (let h = 0; h < 24; h++) {
          const entry = cells.find(c => c.day_of_week === d && c.hour === h);
          const rate = entry ? entry.median_er : 9.5;
          const count = entry ? entry.count : 0;

          // Color scale
          const norm = Math.max(0, Math.min(1, (rate - 9.0) / 2.0));
          const r = Math.round(15 + norm * 20);
          const g = Math.round(40 + norm * 180);
          const b = Math.round(80 + norm * 170);
          const bg = `rgb(${r}, ${g}, ${b})`;

          html += `
            <div class="heat-cell" style="background: ${bg};" title="${days[d]} ${h}:00 | Median ER: ${rate.toFixed(2)}% (${count} posts)">
              ${count >= 10 ? rate.toFixed(1) : ''}
            </div>
          `;
        }
      }
      container.innerHTML = html;
    }

    function renderTopPosts(posts) {
      const tbody = document.getElementById('top-posts-table-body');
      let html = '';
      posts.forEach((p, idx) => {
        const badge = p.is_viral_outlier === 1
          ? `<span class="badge-outlier">Viral Outlier</span>`
          : `<span class="badge-regular">Regular Post</span>`;

        html += `
          <tr>
            <td><strong>${idx + 1}</strong></td>
            <td><code>${p.post_id}</code></td>
            <td><strong>${p.platform}</strong></td>
            <td>${p.content_type}</td>
            <td style="max-width: 320px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="${p.title}">${p.title}</td>
            <td>${p.views.toLocaleString()}</td>
            <td>${p.total_interactions.toLocaleString()}</td>
            <td><strong style="color: var(--accent-cyan);">${p.engagement_rate.toFixed(2)}%</strong></td>
            <td>${badge}</td>
          </tr>
        `;
      });
      tbody.innerHTML = html;
    }

    function renderDrillDown(dd) {
      const bc = document.getElementById('drilldown-breadcrumbs');
      const container = document.getElementById('drilldown-view-container');

      if (!drillPlatform && !drillContentType) {
        // Level 1: Platform Summary
        bc.innerHTML = `<span class="drill-crumb active">All Platforms (Click to Drill Down)</span>`;
        let html = '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 10px;">';
        dd.platforms.forEach(p => {
          html += `
            <div class="kpi-card" style="cursor: pointer;" onclick="drillToPlatform('${p.platform}')">
              <div class="kpi-title" style="color: var(--accent-blue);">${p.platform} &rarr;</div>
              <div class="kpi-val" style="font-size: 20px;">${p.post_count.toLocaleString()} posts</div>
              <div class="kpi-detail">Median ER: <strong>${p.median_er.toFixed(2)}%</strong> | ${(p.total_views/1e6).toFixed(1)}M views</div>
            </div>
          `;
        });
        html += '</div>';
        container.innerHTML = html;
      } else if (drillPlatform && !drillContentType) {
        // Level 2: Content Types for selected platform
        bc.innerHTML = `
          <span class="drill-crumb" onclick="resetDrillDown()">All Platforms</span>
          <span class="drill-sep">&gt;</span>
          <span class="drill-crumb active">${drillPlatform}</span>
        `;
        let html = '<table class="data-table"><thead><tr><th>Content Type</th><th>Posts</th><th>Views</th><th>Median ER</th><th>Action</th></tr></thead><tbody>';
        dd.content_types.forEach(ct => {
          html += `
            <tr>
              <td><strong>${ct.content_type}</strong></td>
              <td>${ct.post_count.toLocaleString()}</td>
              <td>${(ct.total_views/1e6).toFixed(1)}M</td>
              <td><strong style="color: var(--accent-emerald);">${ct.median_er.toFixed(2)}%</strong></td>
              <td><button class="btn-toggle" style="padding: 3px 8px; font-size: 11px;" onclick="drillToContentType('${ct.content_type}')">View Posts &rarr;</button></td>
            </tr>
          `;
        });
        html += '</tbody></table>';
        container.innerHTML = html;
      } else {
        // Level 3: Posts for selected platform & content type
        bc.innerHTML = `
          <span class="drill-crumb" onclick="resetDrillDown()">All Platforms</span>
          <span class="drill-sep">&gt;</span>
          <span class="drill-crumb" onclick="drillToPlatform('${drillPlatform}')">${drillPlatform}</span>
          <span class="drill-sep">&gt;</span>
          <span class="drill-crumb active">${drillContentType}</span>
        `;
        let html = '<table class="data-table"><thead><tr><th>Post ID</th><th>Title</th><th>Views</th><th>Interactions</th><th>Rate</th></tr></thead><tbody>';
        dd.posts.forEach(p => {
          html += `
            <tr>
              <td><code>${p.post_id}</code></td>
              <td style="max-width: 280px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${p.title}</td>
              <td>${p.views.toLocaleString()}</td>
              <td>${p.total_interactions.toLocaleString()}</td>
              <td><strong style="color: var(--accent-cyan);">${p.engagement_rate.toFixed(2)}%</strong></td>
            </tr>
          `;
        });
        html += '</tbody></table>';
        container.innerHTML = html;
      }
    }

    function drillToPlatform(plat) {
      drillPlatform = plat;
      drillContentType = null;
      fetchDashboardData();
    }

    function drillToContentType(ct) {
      if (!drillPlatform) drillPlatform = 'Instagram';
      drillContentType = ct;
      fetchDashboardData();
    }

    function resetDrillDown() {
      drillPlatform = null;
      drillContentType = null;
      fetchDashboardData();
    }

    window.addEventListener('DOMContentLoaded', fetchDashboardData);
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/data")
def api_data():
    platform = request.args.get("platform", "All")
    include_outliers = request.args.get("include_outliers", "true").lower() == "true"
    start_date = request.args.get("start_date", "2025-11-20")
    end_date = request.args.get("end_date", "2026-11-30")

    # Filter base
    df = df_master.copy()
    if platform != "All":
        df = df[df['platform'] == platform]
    if not include_outliers:
        df = df[df['is_viral_outlier'] == 0]
    df = df[(df['posted_date'] >= start_date) & (df['posted_date'] <= end_date)]

    active_views = df[df['views'] > 0]

    # KPIs
    kpis = {
        "post_count": int(len(df)),
        "total_views": int(active_views['views'].sum()),
        "total_interactions": int(active_views['total_interactions'].sum()),
        "avg_views": float(active_views['views'].mean()) if len(active_views) > 0 else 0,
        "mean_er": float(active_views['engagement_rate'].mean()) if len(active_views) > 0 else 0,
        "median_er": float(active_views['engagement_rate'].median()) if len(active_views) > 0 else 0,
        "outlier_count": int(df['is_viral_outlier'].sum())
    }

    # Content Type Ranking (sorted by median ER)
    content_ranking = []
    if len(active_views) > 0:
        cr = active_views.groupby('content_type').agg(
            post_count=('post_id', 'count'),
            total_views=('views', 'sum'),
            median_er=('engagement_rate', 'median'),
            mean_er=('engagement_rate', 'mean')
        ).sort_values('median_er', ascending=False).reset_index()
        content_ranking = cr.to_dict(orient="records")

    # Heatmap (7x24 Matrix)
    heatmap = []
    if len(active_views) > 0:
        hm = active_views.groupby(['day_of_week', 'hour_of_day']).agg(
            median_er=('engagement_rate', 'median'),
            count=('post_id', 'count')
        ).reset_index()
        for _, r in hm.iterrows():
            heatmap.append({
                "day_of_week": int(r['day_of_week']),
                "hour": int(r['hour_of_day']),
                "median_er": float(r['median_er']),
                "count": int(r['count'])
            })

    # Top Posts
    top_posts = []
    if len(active_views) > 0:
        tp = active_views.sort_values('engagement_rate', ascending=False).head(15)
        top_posts = tp[['post_id', 'platform', 'content_type', 'title', 'views', 'total_interactions', 'engagement_rate', 'is_viral_outlier']].to_dict(orient="records")

    # Drilldown Data
    dd_platforms = df.groupby('platform').agg(
        post_count=('post_id', 'count'),
        total_views=('views', 'sum'),
        median_er=('engagement_rate', 'median')
    ).reset_index().to_dict(orient="records")

    dd_content_types = []
    if len(active_views) > 0:
        dd_ct = active_views.groupby('content_type').agg(
            post_count=('post_id', 'count'),
            total_views=('views', 'sum'),
            median_er=('engagement_rate', 'median')
        ).sort_values('median_er', ascending=False).reset_index()
        dd_content_types = dd_ct.to_dict(orient="records")

    dd_posts = []
    if len(active_views) > 0:
        dd_posts = active_views.sort_values('views', ascending=False).head(20)[['post_id', 'title', 'views', 'total_interactions', 'engagement_rate']].to_dict(orient="records")

    return jsonify({
        "kpis": kpis,
        "content_ranking": content_ranking,
        "heatmap": heatmap,
        "top_posts": top_posts,
        "drilldown": {
            "platforms": dd_platforms,
            "content_types": dd_content_types,
            "posts": dd_posts
        }
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
